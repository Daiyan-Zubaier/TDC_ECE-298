#!/usr/bin/env python3
"""Canonical transistor benches and their Xschem views share these definitions.
Sources drive only supplies/external stimuli. All DUT logic is generated GF180.
"""
from functools import lru_cache
from dataclasses import dataclass, field
from pathlib import Path
import json
import re
import math
from project import ROOT, manifest, pdk_root, SC, digest

# Fine Vernier stage count. Extended from 9 to 13 to widen the catch-up range;
# keep this the single source for fine tap/encoder widths in the benches.
FINE_STAGES = 13


@dataclass
class Bench:
    name: str
    title: str
    stop: float
    step: float = 0.02  # ns, maximum integration step (adaptive steps may be smaller)
    corner: str = "typical"
    vdd: float = 3.3
    temp: float = 25
    instances: list = field(default_factory=list)
    lines: list = field(default_factory=list)
    graphs: list = field(default_factory=list)
    measures: list = field(default_factory=list)
    checks: list = field(default_factory=list)
    metadata: dict = field(default_factory=dict)

    def add(self, name, module, **nets):
        ports = manifest()["modules"][module]["ports"]
        mapping = {
            p: nets.get(p, "VDD" if p == "VPWR" else "VSS" if p == "VGND" else p)
            for p in ports
        }
        self.instances.append((name, module, mapping))
        return mapping

    def sample(self, name, node, time):
        self.measures.append(f".meas tran {name} FIND v({node}) AT={time:g}n")

    def bitcheck(self, name, nodes, time, expected):
        for i, n in enumerate(nodes):
            self.sample(f"{name}_{i}", n, time)
        self.checks.append({"name": name, "width": len(nodes), "expected": expected})

    def body(self, include=True):
        lines = (
            [".include pdk_models.spice", ".include circuit_models.spice"]
            if include
            else []
        )
        lines += [
            f"VDD VDD 0 {self.vdd}",
            "VSS VSS 0 0",
            f".temp {self.temp}",
            ".option numdgt=15 measdgt=12",
        ]
        lines += self.lines
        return "\n".join(lines) + "\n"

    def simulation(self):
        vectors = list(
            dict.fromkeys(
                [v for _, group in self.graphs for v in group]
                + re.findall(r"v\([^)]+\)", "\n".join(self.measures))
            )
        )
        return (
            f".tran {self.step:g}n {self.stop:g}n 0 {self.step:g}n\n.save "
            + " ".join(vectors)
            + "\n"
            + "\n".join(self.measures)
            + f"\n.control\nset filetype=binary\nset numdgt=15\nrun\nwrite {self.name}.raw\nset wr_singlescale\nset wr_vecnames\nwrdata {self.name}.dat "
            + " ".join(vectors)
            + "\nquit\n.endc\n"
        )

    def deck(self):
        lines = [self.title + " | transistor-level prelayout", self.body()]
        for name, mod, nets in self.instances:
            lines.append(
                name
                + " "
                + " ".join(nets[p] for p in manifest()["modules"][mod]["ports"])
                + " "
                + mod
            )
        return "\n".join(lines) + "\n" + self.simulation() + ".end\n"


def bus(prefix, width):
    return [f"{prefix}_{i}" for i in range(width)]


def volt(nodes):
    return [f"v({n})" for n in nodes]


def pulse(node, delay, width=60, period=200, vdd=3.3):
    return f"V{node} {node} 0 PULSE(0 {vdd} {delay:g}n 20p 20p {width:g}n {period:g}n)"


def conditions(bench, corner, vdd, temp):
    bench.corner = corner
    bench.vdd = vdd
    bench.temp = temp
    return bench


def counter():
    b = Bench(
        "coarse_counter", "4-bit falling-edge counter: reset, hold, rollover", 405, 0.1
    )
    b.add("Xdut", "tdc_coarse_counter")
    b.lines = [
        pulse("clk", 5, 9.98, 20),
        "Varm arm_n 0 PWL(0 0 12n 0 12.02n 3.3 362n 3.3 362.02n 0)",
        "Ven enable 0 PWL(0 3.3 337n 3.3 337.02n 0)",
    ]
    b.graphs = [
        ("Clock, reset and enable", volt(["clk", "arm_n", "enable"])),
        ("Counter bits, least significant first", volt(bus("count", 4))),
    ]
    b.bitcheck("reset", bus("count", 4), 10, 0)
    for i in range(1, 17):
        b.bitcheck(f"fall_{i}", bus("count", 4), 19 + 20 * (i - 1), i % 16)
        b.bitcheck(f"rise_hold_{i}", bus("count", 4), 29 + 20 * (i - 1), i % 16)
    b.bitcheck("disabled", bus("count", 4), 359, 1)
    b.bitcheck("asynchronous_reset", bus("count", 4), 369, 0)
    return b


def medium(interval=7, corner="typical", vdd=3.3, temp=25, name="medium"):
    b = conditions(
        Bench(
            name,
            "Loaded system medium chain and shared encoder",
            max(110, interval + 55),
            0.02,
        ),
        corner,
        vdd,
        temp,
    )
    b.add("Xdut", "tdc_medium", **{p: p for p in bus("therm", 16)})
    b.add("Xencoder", "therm_encoder")
    b.lines = [
        pulse("launch", 5, b.stop - 10, 400, vdd),
        pulse("capture", 5 + interval, b.stop - 10, 400, vdd),
    ]
    taps = [f"xdut.taps_{i}" for i in range(32)]
    b.graphs = [
        ("Launch and capture", volt(["launch", "capture"])),
        *[
            (f"Loaded cells {j} to {j+7}", volt(taps[j : j + 8]))
            for j in range(0, 32, 8)
        ],
        ("Captured thermometer (first tap is therm_0)", volt(bus("therm", 16))),
        ("Shared encoder and flags", volt(bus("code", 4) + ["overflow", "bubble"])),
        ("Supply current", ["i(VDD)"]),
    ]
    for i in range(32):
        b.measures.append(f".meas tran tap{i} WHEN v({taps[i]})={vdd/2} RISE=1")
    for p in bus("therm", 16) + bus("code", 4) + ["overflow", "bubble"]:
        b.sample(p, p, max(80, interval + 25))
    b.metadata = {"interval_ns": interval, "kind": "medium"}
    return b


def fine(interval=0.4, corner="typical", vdd=3.3, temp=25, name="fine"):
    b = conditions(
        Bench(name, "Thirteen-stage Vernier and shared encoder", 45, 0.005),
        corner,
        vdd,
        temp,
    )
    b.add("Xdut", "tdc_vernier")
    b.add(
        "Xencoder",
        "fine_encoder",
        **{f"therm_{i}": f"fine_{i}" for i in range(FINE_STAGES)},
    )
    b.lines = [
        pulse("slow_in", 5, 25, 100, vdd),
        pulse("fast_in", 5 + interval, 25, 100, vdd),
    ]
    b.graphs = [
        ("Input edges", volt(["slow_in", "fast_in"])),
        ("Slow path", volt([f"xdut.slow_{i}" for i in range(FINE_STAGES)])),
        ("Fast path", volt([f"xdut.fast_{i}" for i in range(FINE_STAGES)])),
        ("All comparator outputs", volt(bus("fine", FINE_STAGES))),
        ("Code and validity", volt(bus("code", 4) + ["overflow", "bubble"])),
    ]
    for path in ("slow", "fast"):
        for i in range(FINE_STAGES):
            b.measures.append(
                f".meas tran {path}{i} WHEN v(xdut.{path}_{i})={vdd/2} RISE=1"
            )
    for p in bus("fine", FINE_STAGES) + bus("code", 4) + ["overflow", "bubble"]:
        b.sample(p, p, 25)
    b.metadata = {"interval_ns": interval, "kind": "fine"}
    return b


def vcd(bias=2.8, corner="typical", vdd=3.3, temp=25, loaded=False, name="vcd"):
    b = conditions(
        Bench(
            name,
            "VCTRL supply island"
            + (" with loaded Vernier" if loaded else " with 5 fF output load"),
            100,
            0.005,
        ),
        corner,
        vdd,
        temp,
    )
    b.add("Xdelay", "tdc_vcd", I="launch", Z="delayed")
    b.lines = [
        pulse("input", 5, 60, 200, vdd),
        f"VCTRL VCTRL 0 {bias}",
        f"Xdriver input launch VDD VDD VSS VSS {SC}__buf_4",
    ]
    if loaded:
        b.add("Xdut", "tdc_vernier", slow_in="launch", fast_in="delayed")
        b.add(
            "Xencoder",
            "fine_encoder",
            **{f"therm_{i}": f"fine_{i}" for i in range(FINE_STAGES)},
        )
        b.lines.append(f"Xstatus delayed status VDD VDD VSS VSS {SC}__buf_4")
        for p in bus("fine", FINE_STAGES) + bus("code", 4) + ["overflow", "bubble"]:
            b.sample(p, p, 50)
    else:
        b.lines.append("Cload delayed 0 5f")
    b.graphs = [
        (
            "Launch, delayed output and control supply",
            volt(["launch", "delayed", "VCTRL"]),
        ),
        (
            "Internal supply-island nodes",
            volt(["xdelay.delayed_1", "xdelay.delayed_2"]),
        ),
        ("Core and control source currents", ["i(VDD)", "i(VCTRL)"]),
    ]
    if loaded:
        b.graphs += [
            ("All comparisons", volt(bus("fine", FINE_STAGES))),
            ("Slow chain", volt([f"xdut.slow_{i}" for i in range(FINE_STAGES)])),
            ("Fast chain", volt([f"xdut.fast_{i}" for i in range(FINE_STAGES)])),
            ("Code and status", volt(bus("code", 4) + ["overflow", "bubble"])),
        ]
    b.measures += [
        f".meas tran delay TRIG v(launch) VAL={vdd/2} RISE=1 TARG v(delayed) VAL={vdd/2} RISE=1",
        f".meas tran rise TRIG v(delayed) VAL={vdd*.1} RISE=1 TARG v(delayed) VAL={vdd*.9} RISE=1",
        f".meas tran fall TRIG v(delayed) VAL={vdd*.9} FALL=1 TARG v(delayed) VAL={vdd*.1} FALL=1",
    ]
    # Gear2 avoids trapezoidal current ringing on ideal supplies.
    b.lines.append(".option method=gear maxord=2")
    b.sample("high", "delayed", 50)
    b.sample("low", "delayed", 90)
    b.metadata = {
        "vctrl": bias,
        "kind": "demo" if loaded else "vcd",
        "integration": "gear2",
    }
    return b


def encoders():
    b = Bench(
        "encoders",
        "Shared medium/fine encoders: valid codes, saturation and bubbles",
        440,
        0.1,
    )
    b.add(
        "Xm",
        "therm_encoder",
        **{
            p: "m_" + p
            for p in manifest()["modules"]["therm_encoder"]["ports"]
            if p not in ("VPWR", "VGND")
        },
    )
    b.add(
        "Xf",
        "fine_encoder",
        **{
            p: "f_" + p
            for p in manifest()["modules"]["fine_encoder"]["ports"]
            if p not in ("VPWR", "VGND")
        },
    )
    patterns = [
        ((1 << i) - 1, ((1 << FINE_STAGES) - 1) ^ ((1 << min(i, FINE_STAGES)) - 1))
        for i in range(17)
    ] + [(0x000A, 0x1514), (0x5555, 0x1555), (0xFFFF, 0), (0, (1 << FINE_STAGES) - 1)]
    for prefix, width, index in [("m", 16, 0), ("f", FINE_STAGES, 1)]:
        for bit in range(width):
            points = ["0 0"]
            for j, p in enumerate(patterns):
                prev = 0 if j == 0 else patterns[j - 1][index]
                points += [
                    f"{5+j*20}n {3.3*((prev>>bit)&1)}",
                    f"{5.02+j*20}n {3.3*((p[index]>>bit)&1)}",
                ]
            b.lines.append(
                f"V{prefix}{bit} {prefix}_therm_{bit} 0 PWL(" + " ".join(points) + ")"
            )
        b.graphs.append(
            (
                prefix + " encoder outputs",
                volt(
                    bus(prefix + "_code", 4)
                    + [prefix + "_overflow", prefix + "_bubble"]
                ),
            )
        )
    for j, (m, f) in enumerate(patterns):
        mb = any(not (m >> i & 1) and (m >> (i + 1) & 1) for i in range(15))
        fb = any((f >> i & 1) and not (f >> (i + 1) & 1) for i in range(FINE_STAGES - 1))
        for prefix, code, overflow, bubble in [
            ("m", m.bit_count() % 16, m == 65535, mb),
            ("f", FINE_STAGES - f.bit_count(), f == 0, fb),
        ]:
            b.bitcheck(
                f"{prefix}_pattern{j}",
                bus(prefix + "_code", 4) + [prefix + "_overflow", prefix + "_bubble"],
                19 + j * 20,
                code + (int(overflow) << 4) + (int(bubble) << 5),
            )
    return b


def system(
    mode=0,
    interval=47.4,
    bias=2.8,
    name="system",
    repeat=False,
    timeout=False,
    start_shift=0,
):
    b = Bench(
        name,
        "Full mapped TDC: " + ("internal fine demo" if mode else "external CCCCMMMM"),
        1600 if not repeat else 2800,
        0.025 if mode else 0.1,
    )
    b.add("Xdut", "tt_um_tdc")
    b.lines = [
        pulse("clk", 10, 9.98, 20),
        "Vrst rst_n 0 PWL(0 0 45n 0 45.02n 3.3)",
        "Vena ena 0 3.3",
        f"Vctrl ua_0 0 {bias}",
        f"Vmode ui_in_6 0 {mode*3.3}",
        pulse("ui_in_0", 600 + start_shift, 60, 1200 if repeat else 10000),
    ]
    for p in (
        bus("uio_in", 8)
        + bus("ua", 8)[1:]
        + ["ui_in_2", "ui_in_3", "ui_in_4", "ui_in_5", "ui_in_7"]
    ):
        b.lines.append(f"Vzero_{p} {p} 0 0")
    b.lines.append(
        "Vstop ui_in_1 0 0"
        if timeout
        else pulse("ui_in_1", 610 + interval, 80, 1200 if repeat else 10000)
    )
    b.graphs = [
        (
            "Reference clock and requests",
            volt(["clk", "ui_in_0", "ui_in_1", "ui_in_6", "rst_n"]),
        ),
        (
            "Launch and capture handshake",
            volt(
                [
                    "xdut.start_launched",
                    "xdut.stop_launched",
                    "xdut.stop_captured",
                    "xdut.demo_launch",
                    "xdut.demo_delayed",
                ]
            ),
        ),
        ("Four-bit coarse count", volt([f"xdut.coarse_{i}" for i in range(4)])),
        ("Medium snapshots", volt([f"xdut.stop_medium_{i}" for i in range(16)])),
        ("Fine snapshots", volt([f"xdut.demo_fine_{i}" for i in range(FINE_STAGES)])),
        ("Raw byte", volt(bus("uo_out", 8))),
        ("DONE, BUSY, ERROR", volt(bus("uio_out", 3))),
        ("Supply currents", ["i(VDD)", "i(Vctrl)"]),
        ("VCTRL supply", ["v(ua_0)"]),
        (
            "Medium propagation taps",
            volt(
                [f"xdut.xstop_endpoint.xmedium.taps_{2*i+1}" for i in (0, 3, 7, 11, 15)]
            ),
        ),
        (
            "Fine slow propagation",
            volt([f"xdut.xdemo_vernier.slow_{i}" for i in range(FINE_STAGES)]),
        ),
        (
            "Fine fast propagation",
            volt([f"xdut.xdemo_vernier.fast_{i}" for i in range(FINE_STAGES)]),
        ),
    ]
    b.bitcheck("reset_data", bus("uo_out", 8), 30, 0)
    b.bitcheck("reset_status", bus("uio_out", 3), 30, 0)
    b.bitcheck("output_enable", bus("uio_oe", 8), 30, 7)
    b.bitcheck("busy", bus("uio_out", 2), 650, 2)
    # Timeout and fine saturation are explicitly checked by the runner.
    for shot in range(2 if repeat else 1):
        time = 1500 + 1200 * shot
        if not mode and not timeout and interval < 300:
            # A late valid capture still needs both 16-cycle SETTLE and CLEAR
            # windows plus synchronization. Do not sample DONE prematurely.
            capture_edge = 610 + 20 * (math.floor(interval / 20) + 1)
            time = max(time, capture_edge + 800 + 1200 * shot)
        b.stop = max(b.stop, time + 100)
        for i, p in enumerate(bus("uo_out", 8)):
            b.sample(f"raw{shot}_{i}", p, time)
        for i, p in enumerate(bus("uio_out", 3)):
            b.sample(f"status{shot}_{i}", p, time)
        for i, p in enumerate(bus("uo_out", 8)):
            b.sample(f"held{shot}_{i}", p, time + 50)
    b.metadata = {
        "kind": "system",
        "mode": mode,
        "interval_ns": interval,
        "vctrl": bias,
        "repeat": repeat,
        "timeout": timeout,
        "accepted_start_ns": 610,
    }
    if start_shift:
        b.metadata["input_interval_ns"] = interval + 10 - start_shift
        b.metadata["start_shift_ns"] = start_shift
        b.metadata["interval_ns"] = interval - 20 * math.ceil((start_shift - 10) / 20)
        b.metadata["accepted_start_ns"] += interval - b.metadata["interval_ns"]
    return b


def system_sequence():
    b = system(name="system_sequence")
    shots = [
        dict(mode=0, interval_ns=47.4, vctrl=2.8, error=False),
        dict(mode=1, interval_ns=47.4, vctrl=2.8, error=False),
        dict(mode=1, interval_ns=47.4, vctrl=2.0, error=True),
        dict(mode=0, interval_ns=47.4, vctrl=2.8, error=True, timeout=True),
        dict(mode=0, interval_ns=310.0, vctrl=2.8, error=True),
        dict(mode=0, interval_ns=125.8, vctrl=2.8, error=False),
    ]
    b.stop = 1600 + 1800 * (len(shots) - 1)
    b.lines = [
        line
        for line in b.lines
        if not line.startswith(("Vui_in_0 ", "Vui_in_1 ", "Vmode ", "Vctrl "))
    ]
    start = ["0 0"]
    stop = ["0 0"]
    mode = ["0 0"]
    ctrl = ["0 2.8"]
    lastmode = 0
    lastctrl = 2.8
    for i, s in enumerate(shots):
        origin = 610 + 1800 * i
        s["accepted_start_ns"] = origin
        start += [
            f"{origin-10}n 0",
            f"{origin-9.98}n 3.3",
            f"{origin+70}n 3.3",
            f"{origin+70.02}n 0",
        ]
        if not s.get("timeout"):
            when = origin + s["interval_ns"]
            stop += [
                f"{when}n 0",
                f"{when+.02}n 3.3",
                f"{when+80}n 3.3",
                f"{when+80.02}n 0",
            ]
        mode += [f"{origin-500}n {lastmode*3.3}", f'{origin-499.98}n {s["mode"]*3.3}']
        lastmode = s["mode"]
        ctrl += [f"{origin-500}n {lastctrl}", f'{origin-499.98}n {s["vctrl"]}']
        lastctrl = s["vctrl"]
    b.lines += [
        "Vstart ui_in_0 0 PWL(" + " ".join(start) + ")",
        "Vstop ui_in_1 0 PWL(" + " ".join(stop) + ")",
        "Vmode ui_in_6 0 PWL(" + " ".join(mode) + ")",
        "Vctrl ua_0 0 PWL(" + " ".join(ctrl) + ")",
    ]
    b.measures = [
        line
        for line in b.measures
        if not any((" " + p) in line for p in ("raw0_", "status0_", "held0_"))
    ]
    for shot in range(len(shots)):
        for prefix, busname, width in [
            ("raw", "uo_out", 8),
            ("held", "uo_out", 8),
            ("status", "uio_out", 3),
        ]:
            for i, node in enumerate(bus(busname, width)):
                b.sample(
                    f"{prefix}{shot}_{i}",
                    node,
                    1500 + 1800 * shot + (50 if prefix == "held" else 0),
                )
    b.metadata["sequence"] = shots
    b.metadata["scope"] = (
        "Mixed-mode protocol at 100 ps maximum step; fine codes are not precision characterization."
    )
    return b


def defaults():
    return [
        counter(),
        medium(),
        fine(),
        vcd(),
        vcd(loaded=True, name="demo"),
        encoders(),
        system(),
        system(mode=1, name="system_fine"),
    ]


@lru_cache(maxsize=1)
def check_pdk():
    """Refuse to attach a different cell library to a prebuilt circuit manifest."""
    library = pdk_root() / f"gf180mcuD/libs.ref/{SC}"
    for name, expected in manifest()["pdk"].items():
        path = library / name
        if not path.is_file() or digest(path) != expected:
            raise SystemExit(
                f"PDK library differs from synthesis: {path}. Run make synth with this PDK before simulating."
            )


def models(corner="typical"):
    check_pdk()
    p = pdk_root() / "gf180mcuD"
    return (
        f'.include "{p}/libs.tech/ngspice/design.ngspice"\n.lib "{p}/libs.tech/ngspice/sm141064.ngspice" {corner}\n'
        + f'.include "{p}/libs.ref/{SC}/spice/{SC}.spice"\n'
    )


def prepare_models(directory, corner="typical"):
    directory.mkdir(parents=True, exist_ok=True)
    (directory / "pdk_models.spice").write_text(models(corner))
    m = manifest()
    (directory / "circuit_models.spice").write_text(
        "".join(f'.include "{ROOT}/synth/{n}.spice"\n' for n in m["modules"])
    )
