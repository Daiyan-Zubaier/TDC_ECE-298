#!/usr/bin/env python3
"""Prepare shared model includes, netlist Xschem and verify every DUT pin order."""
import re
import subprocess
from project import ROOT, manifest, executable
from benches import defaults, prepare_models
from xschem_views import generate


def main():
    m = manifest()
    generate()
    out = ROOT / "build/sim"
    prepare_models(out)
    for b in defaults():
        proc = subprocess.run(
            [
                executable("xschem"),
                "-n",
                "-q",
                "-x",
                "--rcfile",
                str(ROOT / "schem/xschemrc"),
                str(ROOT / f"schem/testbenches/{b.name}.sch"),
            ],
            cwd=ROOT,
            capture_output=True,
            text=True,
        )
        (out / f"{b.name}_netlist.log").write_text(proc.stdout + proc.stderr)
        diagnostics = proc.stdout + proc.stderr
        if proc.returncode or re.search(
            r"(?im)^\s*(?:Error:|Warning: (?:open net|undriven|short))", diagnostics
        ):
            raise RuntimeError(f"{b.name}: Xschem connectivity check failed\n{diagnostics}")
        text = re.sub(r"\n\s*\+\s*", " ", (out / f"{b.name}.spice").read_text())
        assert not re.search(r"UNCONNECTED|\?\?\?", text), b.name
        assert len(re.findall(r"(?im)^\.end\s*$", text)) == 1, b.name
        assert not re.search(
            r"(?im)^\.subckt", text
        ), "Symbols must reference generated definitions, not netlist hand drawings"
        for inst, n, nets in b.instances:
            match = re.search(r"(?im)^" + inst + r"\s+([^\n]+)", text)
            expected = [nets[p].lower() for p in m["modules"][n]["ports"]] + [n]
            assert match and match[1].lower().split() == expected, (
                b.name,
                inst,
                expected,
                match[1] if match else None,
            )
        print(f"PASS: {b.name}: Xschem pin/bus/supply order matches SPICE manifest")
    # Check closure and duplicated project definitions independently of Xschem.
    definitions = {}
    for n in m["modules"]:
        text = (ROOT / f"synth/{n}.spice").read_text()
        headers = re.findall(r"(?im)^\.subckt\s+(\S+)\s+([^\n]+)", text)
        assert len(headers) == 1 and headers[0][0] == n
        assert headers[0][1].split() == m["modules"][n]["ports"]
        assert n not in definitions
        definitions[n] = 1
        for line in text.splitlines():
            if line.startswith("X"):
                t = line.split()[-1]
                assert t in m["modules"] or t.startswith("gf180mcu_fd_sc_mcu7t5v0__"), t
    print("PASS: one definition per module, complete project include closure")


if __name__ == "__main__":
    main()
