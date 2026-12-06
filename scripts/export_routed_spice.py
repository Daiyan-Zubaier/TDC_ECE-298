#!/usr/bin/env python3
"""Combine the routed ODB, OpenRCX SPEF, vendor transistor cells and VCTRL PEX.

Run in OpenROAD Python. This is interconnect RC plus transistor models, not
full-chip device-layout PEX: supplies outside VCTRL are ideal and standard-cell
internal parasitics are those supplied by the library.
"""

import argparse
import hashlib
import json
from pathlib import Path
import re
import odb

ROOT = Path(__file__).resolve().parents[1]
ap = argparse.ArgumentParser(description=__doc__)
ap.add_argument("--state", type=Path, required=True)
ap.add_argument("--spef", type=Path, required=True)
ap.add_argument("--library", type=Path, required=True)
ap.add_argument("--out", type=Path, required=True)
a = ap.parse_args()
a.out.mkdir(parents=True, exist_ok=False)
state = json.loads(a.state.read_text())
db = odb.dbDatabase.create()
odb.read_db(db, state["odb"])
block = db.getChip().getBlock()
normal = lambda name: name.replace("\\", "")
headers = {
    w[1]: w[2:]
    for line in a.library.read_text().splitlines()
    if (w := line.split()) and w[0].lower() == ".subckt"
}
macro = ROOT / "layout/tdc_vcd/final/extraction/tdc_vcd_pex.spice"
macro_words = next(
    line.split()
    for line in macro.read_text().splitlines()
    if line.lower().startswith(".subckt")
)
headers["tdc_vcd"] = macro_words[2:]
aliases, net_records, section, current = {}, [], None, None
spef_text = a.spef.read_text()
assert "*C_UNIT 1 PF" in spef_text and "*R_UNIT 1 OHM" in spef_text
assert '"PIN_CAP NONE"' in spef_text, "Do not double-count transistor input capacitance"
for line in spef_text.splitlines():
    w = line.split()
    if not w:
        continue
    if w[0] in ("*NAME_MAP", "*PORTS", "*CONN", "*CAP", "*RES", "*END"):
        section = w[0]
    elif w[0] == "*D_NET":
        current = dict(name=aliases[w[1]], conn=[], cap=[], res=[])
        net_records.append(current)
        section = None
    elif section == "*NAME_MAP":
        aliases[w[0]] = normal(w[1])
    elif section == "*CONN":
        current["conn"].append((w[0], w[1], w[2]))
    elif section in ("*CAP", "*RES"):
        current["cap" if section == "*CAP" else "res"].append(w[1:])


def expand(token):
    first, *rest = token.split(":", 1)
    return aliases.get(first, normal(first)) + (":" + rest[0] if rest else "")


nodes = {}


def node(token):
    key = expand(token)
    if key not in nodes:
        nodes[key] = "n" + str(len(nodes))
    return nodes[key]


pins, ports, rc_lines, coupled = {}, {}, [], {}
net_names = set()
res_count = cap_count = zero_res = 0
for record in net_records:
    assert record["name"] not in net_names
    net_names.add(record["name"])
    parent = {}

    def root(n):
        parent.setdefault(n, n)
        if parent[n] != n:
            parent[n] = root(parent[n])
        return parent[n]

    for kind, token, direction in record["conn"]:
        key, value = expand(token), node(token)
        target = pins if kind == "*I" else ports
        assert kind in ("*I", "*P") and key not in target
        target[key] = value
    for first, second, value in record["res"]:
        first, second = node(first), node(second)
        parent[root(first)] = root(second)
        resistance = float(value)
        assert resistance >= 0
        zero_res += resistance == 0
        rc_lines.append(
            f"Rwire{res_count} {first} {second} {max(resistance, 1e-6):.12g}"
        )
        res_count += 1
    connectors = {root(node(token)) for _, token, _ in record["conn"]}
    assert len(connectors) == 1, (
        record["name"],
        "Disconnected SPEF terminals",
        connectors,
    )
    for words in record["cap"]:
        first = node(words[0])
        second = node(words[1]) if len(words) == 3 else "VGND"
        value = float(words[-1])
        assert value >= 0
        if value == 0:
            continue
        if len(words) == 3:
            key = tuple(sorted((first, second)))
            if key in coupled:
                assert abs(coupled[key] - value) < 1e-12, key
                continue
            coupled[key] = value
        rc_lines.append(f"Cwire{cap_count} {first} {second} {value:.12g}p")
        cap_count += 1


def bare_net(net):
    name = normal(net.getName())
    if name in ("VPWR", "VGND"):
        return name
    return node("@unrouted:" + name)


bt_nodes = {}
for term in block.getBTerms():
    name = normal(term.getName())
    bt_nodes[name] = ports.get(name, bare_net(term.getNet()))

cell_lines, used_pins, used_ports = [], set(), set()
probe_sources = {}
cell_counts = {}
rail_only_omitted = {}
for inst in block.getInsts():
    name, master = normal(inst.getName()), inst.getMaster().getName()
    assert master in headers, (name, master, "Missing transistor model")
    if all(str(t.getSigType()) in ("POWER", "GROUND") for t in inst.getITerms()):
        # Under this bench's IDEAL rails, supply-only fillers cannot influence
        # a signal. Omit their many decap transistors, with explicit accounting.
        # This reduction is invalid for supply-current/IR/EM/noise analysis.
        assert all(
            t.getNet() and t.getNet().getName() in ("VPWR", "VGND")
            for t in inst.getITerms()
        )
        rail_only_omitted[master] = rail_only_omitted.get(master, 0) + 1
        continue
    mapping = {}
    for term in inst.getITerms():
        pin = term.getMTerm().getName()
        key = name + ":" + pin
        net = term.getNet()
        if key in pins:
            used_pins.add(key)
            mapped = pins[key]
        elif net:
            assert normal(net.getName()) not in net_names, (key, "Missing routed pin")
            mapped = bare_net(net)
        else:
            mapped = node("@open:" + key)
        mapping[pin] = mapped
        if net and str(term.getIoType()) == "OUTPUT":
            probe_sources[normal(net.getName())] = mapped
    # Physical-only filler/tap LEFs expose rails but omit separate well pins.
    # Their vendor SPICE still lists the well ports, tied to those same rails.
    for well, rail in (("VNW", "VDD"), ("VPW", "VSS")):
        if well in headers[master] and well not in mapping:
            assert (
                inst.getMaster().isFiller() or "fill" in master or "endcap" in master
            ), master
            mapping[well] = mapping[rail]
    assert set(mapping) == set(headers[master]), (name, set(mapping), headers[master])
    cell_lines.append(
        "Xcell"
        + str(len(cell_lines))
        + " "
        + " ".join(mapping[p] for p in headers[master])
        + " "
        + (macro_words[1] if master == "tdc_vcd" else master)
    )
    cell_counts[master] = cell_counts.get(master, 0) + 1
assert used_pins == set(pins), ("Unknown SPEF pins", set(pins) - used_pins)
assert set(ports) <= set(bt_nodes), ("Unknown SPEF ports", set(ports) - set(bt_nodes))

manifest = json.loads((ROOT / "synth/manifest.json").read_text())
canonical_ports = manifest["modules"]["tt_um_tdc"]["ports"]
canonical_name = lambda n: re.sub(r"\[(\d+)\]", r"_\1", n)
physical_ports = {canonical_name(k): v for k, v in bt_nodes.items()}
assert set(canonical_ports) == set(physical_ports)
# Give each real extracted endpoint its external port name directly. This is
# exact node renaming, with no extra ideal voltage sources or matrix equations.
assert len(set(physical_ports.values())) == len(
    physical_ports
), "Review coincident physical ports"
renames = {value: port for port, value in physical_ports.items()}


def rename_line(line):
    return " ".join(renames.get(word, word) for word in line.split())


cell_lines = [rename_line(line) for line in cell_lines]
rc_lines = [rename_line(line) for line in rc_lines]
probes = {}
for name, value in probe_sources.items():
    parts = canonical_name(name).split("/")
    alias = ".".join(["x" + p for p in parts[:-1]] + [parts[-1]])
    probes[alias] = renames.get(value, value)
# Observe the real driver nodes directly through this name map. Adding hundreds
# of unity-gain probe sources needlessly enlarges and ill-conditions the matrix.
lines = [
    "* Routed interconnect RC + vendor transistor cells + extracted VCTRL.",
    ".subckt tt_um_tdc_routed " + " ".join(canonical_ports),
    *cell_lines,
    *rc_lines,
    ".ends tt_um_tdc_routed",
]
(a.out / "circuit.spice").write_text(macro.read_text() + "\n" + "\n".join(lines) + "\n")
report = dict(
    classification=__doc__.split("\n\n")[0],
    supplies="Ideal outside extracted VCTRL macro",
    spef_nets=len(net_records),
    spef_instance_pins=len(pins),
    spef_ports=len(ports),
    wire_resistors=res_count,
    wire_capacitors=cap_count,
    zero_resistors_floored_1uohm=zero_res,
    cells=cell_counts,
    rail_only_fillers_omitted=rail_only_omitted,
    omission_scope="Ideal-rail functional simulation only; rail currents exclude supply-only fillers",
    probe_nodes=probes,
    hashes={
        str(p): hashlib.sha256(p.read_bytes()).hexdigest()
        for p in (Path(state["odb"]), a.spef, a.library, macro)
    },
)
(a.out / "export.json").write_text(json.dumps(report, indent=2) + "\n")
print(
    f"PASS: all {len(pins)} SPEF cell pins accounted for; {res_count} wire R, {cap_count} wire C"
)
