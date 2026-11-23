#!/usr/bin/env python3
"""Generate explicit-pin symbols and editable benches from the electrical manifest."""
from project import ROOT, manifest
from benches import defaults

HEADER = "v {xschem version=3.4.4 file_version=1.2}\nG {}\nK {}\nV {}\nS {}\nE {}\n"


def symbol(name, module):
    pins = []
    left = right = 0
    for p in module["ports"]:
        direction = module["directions"][p]
        if direction == "output":
            x = 180
            y = right * 24
            right += 1
        else:
            x = -180
            y = left * 24
            left += 1
        pins.append((p, x, y, direction))
    height = max(left, right) * 24
    s = HEADER.replace(
        "K {}",
        f'K {{type=primitive\nformat="@name @pinlist {name}"\ntemplate="name=X1"}}',
    )
    s += f"B 4 -160 -40 160 {height} {{fill=false}}\nT {{{name}}} -150 -32 0 0 0.22 0.22 {{}}\n"
    s += "T {@name} -150 -62 0 0 0.2 0.2 {}\n"
    for p, x, y, d in pins:
        s += f'L 4 {x} {y} {160 if x>0 else -160} {y} {{}}\nB 5 {x-2.5} {y-2.5} {x+2.5} {y+2.5} {{name={p} dir={dict(input="in",output="out",inout="inout")[d]}}}\n'
        s += f"T {{{p}}} {155 if x>0 else -155} {y-5} 0 {1 if x>0 else 0} 0.16 0.16 {{}}\n"
    return s, pins, height


def generate():
    modules = manifest()["modules"]
    out = ROOT / "schem/generated"
    out.mkdir(exist_ok=True)
    geo = {}
    for n, m in modules.items():
        sym, pins, height = symbol(n, m)
        (out / f"{n}.sym").write_text(sym)
        geo[n] = (pins, height)
    benchdir = ROOT / "schem/testbenches"
    benchdir.mkdir(exist_ok=True)
    for b in defaults():
        s = HEADER + f"T {{{b.title}}} -300 -150 0 0 0.4 0.4 {{}}\n"
        s += "T {AUTHORITATIVE: generated Verilog circuits; TT / 3.3 V / 25 C; prelayout, ideal input and supply sources.} -300 -105 0 0 0.2 0.2 {}\n"
        s += "T {Run simulation, then click LOAD WAVES. Graphs reference actual saved ngspice nodes.} -300 -75 0 0 0.2 0.2 {}\n"
        x = 0
        maxheight = 0
        for inst, n, nets in b.instances:
            pins, h = geo[n]
            maxheight = max(maxheight, h)
            s += f"C {{generated/{n}.sym}} {x} 0 0 0 {{name={inst}}}\n"
            for i, (p, px, py, _) in enumerate(pins):
                s += f"C {{lab_pin.sym}} {x+px} {py} {2 if px>0 else 0} 0 {{name=L_{inst}_{i} lab={nets[p]}}}\n"
            x += 600
        sim = b.body() + b.simulation()
        s += f'C {{code.sym}} -300 {max(maxheight+150,len(b.graphs)*280+100)} 0 0 {{name=SIM only_toplevel=true value="{sim}"}}\n'
        s += f'C {{launcher.sym}} 0 {maxheight+70} 0 0 {{name=LOAD descr="LOAD WAVES" tclcommand="xschem raw_read $netlist_dir/{b.name}.raw tran"}}\n'
        graph_x = max(600, x)
        for i, (label, signals) in enumerate(b.graphs):
            y = i * 280
            current = all(v.lower().startswith("i(") for v in signals)
            ymin, ymax = (-0.001, 0.001) if current else (0, b.vdd * 1.1)
            xmin, xmax = 0, b.stop * 1e-9
            if b.name == "fine":
                xmin, xmax = 4.5e-9, 12e-9
            if b.name == "medium":
                xmax = 50e-9
            if (
                b.name.startswith("system")
                and "fine " in label.lower()
                and "propagation" in label.lower()
            ):
                xmin, xmax = 600e-9, 635e-9
            if b.name.startswith("system") and "medium propagation" in label.lower():
                xmin, xmax = 650e-9, 710e-9
            digital = any(
                word in label.lower()
                for word in (
                    "snapshot",
                    "comparator",
                    "counter bits",
                    "captured thermometer",
                    "raw byte",
                    "code and",
                    "done, busy",
                )
            )
            s += f"T {{{label}}} {graph_x} {y-28} 0 0 0.23 0.23 {{}}\n"
            # Xschem voltage vectors omit v(), current vectors retain i().
            nodes = [v[2:-1] if v.startswith("v(") else v.lower() for v in signals]
            s += (
                f'B 2 {graph_x} {y} {graph_x+1100} {y+230} {{flags=graph\ny1={ymin}\ny2={ymax}\nypos1={ymin}\nypos2={ymax}\nx1={xmin:g}\nx2={xmax:g}\ndivx=8\ndivy=4\nsubdivx=2\nsubdivy=1\nunitx=1\nunity=1\nxlabmag=1\nylabmag=1\ndataset=-1\ncolor="'
                + " ".join(str(4 + j % 12) for j in range(len(nodes)))
                + '"\nnode="'
                + "\n".join(nodes)
                + '"\ndigital='
                + str(int(digital))
                + "\nrainbow="
                + str(int(digital))
                + "}\n"
            )
        (benchdir / f"{b.name}.sch").write_text(s)
    print(
        f"Generated {len(modules)} explicit-pin symbols and {len(defaults())} transistor benches."
    )


if __name__ == "__main__":
    generate()
