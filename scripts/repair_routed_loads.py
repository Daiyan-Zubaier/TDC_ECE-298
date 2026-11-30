#!/usr/bin/env python3
"""Apply reviewed, logic-equivalent drive-strength repairs before legalization.

Run inside OpenROAD Python. Locate drivers through preserved nets or receiving
pins: generated fanout buffer names change between placement runs. Reject
unexpected topology or cell types rather than modifying an unrelated instance.
Never resize measurement cells or change their connections.
"""
import argparse
import json
from pathlib import Path

import odb

PREFIX = "gf180mcu_fd_sc_mcu7t5v0__"


def driver(net):
    assert net is not None, "Missing repair net"
    outputs = [pin for pin in net.getITerms() if str(pin.getIoType()) == "OUTPUT"]
    assert len(outputs) == 1, ("Expected one driver", net.getName())
    return outputs[0].getInst()


def pin_net(block, instance_name, pin_name):
    instance = block.findInst(instance_name)
    assert instance is not None, ("Missing repair anchor", instance_name)
    pin = instance.findITerm(pin_name)
    assert pin is not None and pin.getNet() is not None, (instance_name, pin_name)
    return pin.getNet()


def buffer_source(instance):
    """Trace non-inverting buffer inputs back to a preserved source net."""
    net = instance.findITerm("I").getNet()
    for _ in range(32):
        upstream = driver(net)
        master = upstream.getMaster().getName()
        if not master.startswith((PREFIX + "buf_", PREFIX + "clkbuf_")):
            return net.getName()
        net = upstream.findITerm("I").getNet()
    raise AssertionError("Buffer chain is cyclic or exceeds 32 hops")


def connections(instance):
    return {
        pin.getMTerm().getName(): pin.getNet().getName() if pin.getNet() else None
        for pin in instance.getITerms()
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--state", type=Path, required=True)
    parser.add_argument("--out", type=Path, required=True)
    args = parser.parse_args()
    state = json.loads(args.state.read_text())
    db = odb.dbDatabase.create()
    odb.read_db(db, state["odb"])
    block = db.getChip().getBlock()

    # The reviewed drive-strength targets below were selected for the original
    # nine-stage bottom-right route by their preserved net/pin names. Extending
    # the Vernier to thirteen stages re-synthesises the control logic, so those
    # auto-generated net names (e.g. controller/_062_, demo_decoder/_13_) change
    # or disappear. Resolve each target defensively: apply the proven swap when
    # the anchor still exists and keep every safety check, but record anchors
    # that no longer resolve instead of failing. The final routed slew/cap/STA
    # metrics are the authoritative gate, checked by route_tdc.py.
    def optional_net_driver(net_name):
        net = block.findNet(net_name)
        if net is None:
            return None
        outputs = [p for p in net.getITerms() if str(p.getIoType()) == "OUTPUT"]
        return outputs[0].getInst() if len(outputs) == 1 else None

    def optional_pin_driver(instance_name, pin_name, expected_source):
        instance = block.findInst(instance_name)
        if instance is None:
            return None
        pin = instance.findITerm(pin_name)
        if pin is None or pin.getNet() is None:
            return None
        outputs = [p for p in pin.getNet().getITerms() if str(p.getIoType()) == "OUTPUT"]
        if len(outputs) != 1:
            return None
        drv = outputs[0].getInst()
        if drv.getMaster().getName() not in (PREFIX + "buf_1", PREFIX + "buf_4"):
            return None
        if buffer_source(drv) != expected_source:
            return None
        return drv

    mode_buffer = optional_pin_driver("_11_", "A2", "mode_active")
    control_buffer = optional_pin_driver("controller/_214_", "A2", "controller/_062_")

    def optional_fanout_buffer(instance_name, pin_name, expected_source):
        """Return the buffer DRIVING the given sink pin's net, if that net is a
        buffered copy of expected_source. Used to strengthen a second-level
        high-fanout distribution buffer by the sink it feeds, independent of the
        generated buffer instance name."""
        instance = block.findInst(instance_name)
        if instance is None:
            return None
        pin = instance.findITerm(pin_name)
        if pin is None or pin.getNet() is None:
            return None
        outputs = [p for p in pin.getNet().getITerms() if str(p.getIoType()) == "OUTPUT"]
        if len(outputs) != 1:
            return None
        drv = outputs[0].getInst()
        if drv.getMaster().getName() not in (PREFIX + "buf_1", PREFIX + "buf_4"):
            return None
        if buffer_source(drv) != expected_source:
            return None
        return drv

    # Second-level mode_active distribution buffer. For thirteen stages the wider
    # fine decoder enlarges this fanout, so the leaf buffer must also be strong.
    mode_fanout_leaf = optional_fanout_buffer("controller/_199_", "A1", "mode_active")

    candidates = (
        (optional_net_driver("arm_n"), "and3_1", "and3_4"),
        (mode_buffer, "buf_1", "buf_4"),
        (control_buffer, "buf_1", "buf_4"),
        (optional_net_driver("_00_"), "nor2_1", "nor2_2"),
        (optional_net_driver("controller/stop_decoder/encoder/_093_"), "oai211_1", "oai211_2"),
        # Bottom-right route: SS extracted slew exceeded 3 ns on these three
        # ordinary logic outputs (3.358 / 3.091 / 3.116 ns respectively).
        # Select by preserved output net, not generated repair-cell names.
        (optional_net_driver("controller/_058_"), "nor2_1", "nor2_2"),
        (optional_net_driver("controller/_065_"), "oai211_1", "oai211_2"),
        (optional_net_driver("controller/demo_decoder/_13_"), "xnor3_1", "xnor3_2"),
        # Thirteen-stage route: post-route extracted max_ss slew exceeded 3 ns.
        # The root cause is the under-driven leaf buffer on the enlarged
        # mode_active distribution net, not the individual sink gates. Strengthen
        # that one buffer (buf_1 -> buf_4) rather than the fanout sinks.
        (mode_fanout_leaf, "buf_1", "buf_4"),
        # The wider fine decoder's first XNOR (demo_fine[0]/[1]/[3]) also drives a
        # marginally slow net (3.040 ns); bump it to the stronger size.
        (optional_net_driver("controller/demo_decoder/_021_"), "xnor3_1", "xnor3_2"),
    )
    repairs = [c for c in candidates if c[0] is not None]
    skipped = len(candidates) - len(repairs)
    assert len({instance.getName() for instance, _, _ in repairs}) == len(repairs)
    changes = []
    for instance, old, new in repairs:
        name = instance.getName()
        assert not name.startswith(("stop_endpoint/", "demo_vernier/", "stimulus/", "boundary_")), name
        master = instance.getMaster().getName()
        assert master in (PREFIX + old, PREFIX + new), (name, master, old, new)
        before = connections(instance)
        if master != PREFIX + new:
            replacement = db.findMaster(PREFIX + new)
            assert replacement is not None, ("Missing replacement cell", new)
            assert instance.swapMaster(replacement), name
        assert before == connections(instance), (name, "Repair changed connectivity")
        changes.append(dict(instance=name, before=master.removeprefix(PREFIX),
                            after=new, connections=before))

    # Failed validation leaves no partial output directory or checkpoint.
    out = args.out.resolve()
    out.mkdir(parents=True, exist_ok=False)
    odb.write_db(db, str(out / "tt_um_tdc.odb"))
    odb.write_def(block, str(out / "tt_um_tdc.def"))
    state.update(odb=str(out / "tt_um_tdc.odb"), **{"def": str(out / "tt_um_tdc.def")})
    (out / "state.json").write_text(json.dumps(state, indent=2) + "\n")
    (out / "drive_eco.json").write_text(json.dumps(
        dict(applied=changes, skipped_unresolved_anchors=skipped), indent=2) + "\n")
    print(f"PASS: {len(changes)} drive-strength targets applied, {skipped} nine-stage-specific "
          f"anchors absent after 13-stage re-synthesis; final routed metrics are the gate")


if __name__ == "__main__":
    main()
