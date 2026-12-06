#!/usr/bin/env python3
"""Bundle checked routed views and their evidence, refusing an existing output."""

import argparse
import hashlib
import json
from pathlib import Path
import shutil
import xml.etree.ElementTree as ET

ROOT = Path(__file__).resolve().parents[1]
ap = argparse.ArgumentParser(description=__doc__)
ap.add_argument("--run", type=Path, required=True)
ap.add_argument("--evidence", type=Path, required=True)
ap.add_argument("--simulations", type=Path, required=True)
ap.add_argument("--circuit", type=Path, required=True)
ap.add_argument("--lef", type=Path, required=True)
ap.add_argument("--out", type=Path, required=True)
ap.add_argument(
    "--stage-views",
    action="store_true",
    help="Copy checked top GDS/LEF to repository gds/ and lef/",
)
a = ap.parse_args()
state_path = next(a.run.glob("*-misc-reportmanufacturability/state_out.json"))
state = json.loads(state_path.read_text())
metrics = state["metrics"]
for key in (
    "magic__drc_error__count",
    "design__lvs_error__count",
    "route__antenna_violation__count",
    "design__max_slew_violation__count",
    "design__max_cap_violation__count",
    "design__power_grid_violation__count",
):
    assert metrics[key] == 0, (key, metrics[key])
assert metrics["timing__setup__ws"] >= 0 and metrics["timing__hold__ws"] >= 0
checks = {}
for name, source in [
    ("odb", a.evidence / "odb.json"),
    ("geometry", a.evidence / "geometry.json"),
    ("preservation", a.evidence / "preservation.json"),
    ("simulations", a.simulations / "verification.json"),
    ("interface", a.evidence / "interface.json"),
    ("lef", a.lef.with_suffix(".lef_check.json")),
]:
    checks[name] = json.loads(source.read_text())
    if name != "preservation":
        assert checks[name]["status"] == "PASS", name
drc_files = sorted((a.evidence / "drc").glob("*.lyrdb"))
assert len(drc_files) == 63
markers = sum(len(ET.parse(p).getroot().findall("./items/item")) for p in drc_files)
assert markers == 0
protocol = ET.parse(a.evidence / "protocol.xml").getroot()
assert not protocol.findall(".//failure") and not protocol.findall(".//error")
assert len(protocol.findall(".//testcase")) == 2
sha = lambda p: hashlib.sha256(Path(p).read_bytes()).hexdigest()
stage_sources = (
    {"gds/tt_um_tdc.gds": Path(state["gds"]), "lef/tt_um_tdc.lef": a.lef}
    if a.stage_views
    else {}
)
for name, source in stage_sources.items():
    target = ROOT / name
    assert not target.exists() or sha(target) == sha(source), (
        "Existing staged view differs; preserve/review it first",
        str(target),
    )
assert checks["preservation"]["netlist_sha256"] == sha(state["pnl"])
assert sha(a.evidence / "protocol.pnl.v") == sha(state["pnl"])
assert checks["odb"]["odb_sha256"] == sha(state["odb"])
assert checks["geometry"]["input_sha256"]["magic"] == sha(state["gds"])
assert checks["geometry"]["input_sha256"]["klayout"] == sha(state["klayout_gds"])
assert checks["lef"]["gds_sha256"] == sha(state["gds"])
assert checks["lef"]["final_lef_sha256"] == sha(a.lef)
snapshot_reports = list(a.run.glob("*-openroad-stapostpnr/*/snapshot_paths.rpt"))
assert len(snapshot_reports) == 9
for p in snapshot_reports:
    assert (
        "SNAPSHOT_PATH_SUMMARY captures=33 destinations=9 missing=0 violations=0"
        in p.read_text()
    ), p
sim_inputs = json.loads((a.circuit.parent / "export.json").read_text())
assert sim_inputs["hashes"][state["odb"]] == sha(state["odb"])
assert checks["simulations"]["runs"]
assert all(
    r["routed_circuit_sha256"] == sha(a.circuit) for r in checks["simulations"]["runs"]
)
by_name = {r["name"]: r for r in checks["simulations"]["runs"]}
assert set(by_name) == {
    "routed_external",
    "routed_fine",
    "routed_repeat",
    "routed_timeout",
    "routed_fine_half",
}
for name, result in by_name.items():
    directory = a.simulations / name
    assert result["status"] == "PASS", name
    assert (
        json.loads((directory / "routed_inputs.json").read_text())["status"] == "PASS"
    ), name
    assert sha(directory / (name + ".spice")) == result["deck_sha256"], name
    for suffix in ("raw", "dat"):
        assert sha(directory / (name + "." + suffix)) == result[suffix]["sha256"], (
            name,
            suffix,
        )
execution_sources = json.loads((a.simulations / "execution_sources.json").read_text())
assert all(sha(ROOT / p) == expected for p, expected in execution_sources.items())
for name in ("routed_external", "routed_fine", "routed_repeat", "routed_fine_half"):
    assert all(
        s["flags"] == 1 and not s["snapshot_invalid"] for s in by_name[name]["shots"]
    ), name
assert by_name["routed_fine"]["shots"] == by_name["routed_fine_half"]["shots"]
method = json.loads((a.evidence / "exporter_regression/method.json").read_text())
model_equivalence = json.loads(
    (a.evidence / "exporter_regression/model_equivalence.json").read_text()
)
solver_comparison = json.loads(
    (a.evidence / "exporter_regression/solver_comparison.json").read_text()
)
assert model_equivalence["status"] == solver_comparison["status"] == "PASS"
assert method["exporter_sha256"] == sha(ROOT / "scripts/export_routed_spice.py")
assert method["reference_circuit_sha256"] == model_equivalence["new_sha256"]
reproduction = json.loads((a.evidence / "reproduction_geometry.json").read_text())
assert reproduction["status"] == "PASS"
assert reproduction["input_sha256"]["magic"] == sha(state["gds"])
a.out.mkdir(parents=True, exist_ok=False)
copies = {}


def copy(source, destination):
    source = Path(source)
    dest = a.out / destination
    dest.parent.mkdir(parents=True, exist_ok=True)
    shutil.copy2(source, dest)
    copies[destination] = dict(source=str(source), sha256=sha(source))


for name in ("gds", "def", "odb", "lef", "pnl", "nl", "sdc", "spice"):
    suffix = {"pnl": "pnl.v", "nl": "nl.v"}.get(name, name)
    copy(a.lef if name == "lef" else state[name], "tt_um_tdc." + suffix)
for corner, source in state["spef"].items():
    copy(source, f'spef/tt_um_tdc.{corner.removesuffix("_*")}.spef')
for corner, source in state["sdf"].items():
    copy(source, f"sdf/tt_um_tdc.{corner}.sdf")
copy(state_path, "flow_state.json")
copy(a.run / "resolved.json", "resolved_config.json")
for directory in a.run.glob("*-openroad-stapostpnr"):
    for source in directory.rglob("*.rpt"):
        copy(source, "sta/" + str(source.relative_to(directory)))
for pattern, dest in [
    ("*-netgen-lvs/reports/lvs.netgen.rpt", "lvs.rpt"),
    ("*-netgen-lvs/reports/lvs.netgen.json", "lvs.json"),
    ("*-magic-drc/reports/drc.magic.rpt", "magic_drc.rpt"),
]:
    copy(next(a.run.glob(pattern)), dest)
for p in drc_files:
    copy(p, "klayout_drc/" + p.name)
copy(a.evidence / "drc.log", "klayout_drc.log")
copy(a.evidence / "geometry.json", "geometry.json")
copy(a.evidence / "odb.json", "odb.json")
copy(a.evidence / "preservation.json", "preservation.json")
copy(a.circuit.parent / "export.json", "routed_spice_inputs.json")
copy(a.circuit, "tt_um_tdc_routed_rc.spice")
copy(a.simulations / "verification.json", "routed_simulations.json")
for name in by_name:
    for filename in (
        name + ".spice",
        name + ".log",
        "pdk_models.spice",
        "result.json",
        "routed_inputs.json",
    ):
        copy(a.simulations / name / filename, "simulations/" + name + "/" + filename)
diagnostic = checks["simulations"].get("original_bias_fine_diagnostic")
if diagnostic:
    directory = a.simulations / "original_bias_fine"
    for filename in (
        "routed_fine.spice",
        "routed_fine.log",
        "pdk_models.spice",
        "result.json",
        "routed_inputs.json",
    ):
        copy(directory / filename, "simulations/original_bias_fine/" + filename)
electrical = [
    "# Routed transistor transactions",
    "",
    "Nominal TT, 3.3 V core, 25 °C. These use vendor transistor cells, routed signal RC and VCTRL device/RC extraction with ideal top-level rails.",
    "",
    "| Case | VCTRL (V) | Maximum step (ps) | Raw byte(s) | Flags |",
    "|---|---:|---:|---|---|",
]
for name in (
    "routed_external",
    "routed_fine",
    "routed_repeat",
    "routed_timeout",
    "routed_fine_half",
):
    r = by_name[name]
    raw = ", ".join(f"0x{s['raw']:02X}" for s in r["shots"])
    flags = ", ".join(str(s["flags"]) for s in r["shots"])
    electrical.append(
        f"| {name.removeprefix('routed_')} | {r['metadata']['vctrl']:g} | {r['max_step_ns']*1000:g} | {raw} | {flags} |"
    )
electrical += [
    "",
    "Flags 1 means DONE with no error; flags 5 means DONE + ERROR, expected for the missing-STOP timeout. Every valid result matches the actual saved snapshot bits, and repeated shots show a fresh launch/BUSY handshake. Fine and half-step fine results agree.",
    "",
    "These transactions do not establish delay-bin resolution, PVT/mismatch/aperture coverage, whole-block current, pad/switch limits or IR/EM. Supply-only fillers are omitted under the ideal-rail assumption. Raw waveform/table hashes and source/model hashes are retained in the JSON results.",
    "",
]
if diagnostic:
    electrical += [
        f"The separate original-bias fine transaction at {diagnostic['metadata']['vctrl']:g} V returned "
        + ", ".join(
            f"raw 0x{s['raw']:02X}, flags {s['flags']}, snapshot code {s['snapshot_code']}"
            for s in diagnostic["shots"]
        )
        + ". Its deck and results are retained under `simulations/original_bias_fine/`.",
        "",
    ]
(a.out / "electrical.md").write_text("\n".join(electrical))
copies["electrical.md"] = dict(
    source="Generated from routed_simulations.json", sha256=sha(a.out / "electrical.md")
)
copy(a.evidence / "protocol.xml", "protocol.xml")
copy(a.evidence / "protocol.log", "protocol.log")
for p in (a.evidence / "placement").glob("*"):
    if p.is_file():
        copy(p, "placement/" + p.name)
copy(a.evidence / "drive_eco.json", "drive_eco.json")
copy(a.lef.with_suffix(".lef_check.json"), "lef_check.json")
copy(a.evidence / "interface.json", "interface_checks.json")
copy(a.evidence / "reproduction_geometry.json", "reproduction_geometry.json")
for name in ("method.json", "model_equivalence.json", "solver_comparison.json"):
    copy(a.evidence / "exporter_regression" / name, "exporter_regression/" + name)
copy(a.simulations / "execution_sources.json", "simulation_sources.json")
copy(a.evidence / "route_commands.json", "route_commands.json")
copy(a.evidence / "refinement.json", "refinement.json")
for p in (a.evidence / "diagnostics").rglob("*"):
    if p.is_file():
        copy(p, "diagnostics/" + str(p.relative_to(a.evidence / "diagnostics")))
for p in (a.evidence / "previews").glob("*.png"):
    copy(p, p.name)
source_files = [
    "scripts/route_tdc.py",
    "scripts/plan_measurement_cells.py",
    "scripts/repair_routed_loads.py",
    "scripts/refine_fine_placement.py",
    "scripts/capture_routed.py",
    "scripts/package_routed.py",
    "scripts/simulate_routed_bias.py",
    "scripts/combine_routed_results.py",
    "scripts/export_routed_spice.py",
    "scripts/simulate_routed.py",
    "scripts/check_physical.py",
    "scripts/check_routed_odb.py",
    "scripts/check_routed_geometry.py",
    "scripts/check_snapshot_paths.tcl",
    "scripts/finish_top_lef.py",
    "scripts/check_routed_interface.py",
    "src/tdc.sdc",
    "src/tdc_pnr.sdc",
    "src/tdc_base.sdc",
    "layout/placement/flow_overrides.json",
    "layout/tdc_vcd/macro.json",
    "synth/manifest.json",
    "Makefile",
    "tools/run",
    "tools/layout",
    "tools/spiceinit",
    "tools/layout-requirements.txt",
]
staged = {}
for name, source in stage_sources.items():
    target = ROOT / name
    target.parent.mkdir(parents=True, exist_ok=True)
    if not target.exists():
        shutil.copy2(source, target)
    assert sha(target) == sha(source)
    staged[name] = dict(source=str(source), sha256=sha(target))
report = dict(
    status="PASS",
    scope="Completed block routing with physical, digital timing and transistor transaction checks",
    source_run=str(a.run),
    setup_worst_ns=metrics["timing__setup__ws"],
    hold_worst_ns=metrics["timing__hold__ws"],
    klayout=dict(databases=63, markers=0, antenna=True, density=False),
    checks=checks,
    metrics=metrics,
    reviewed_exception="capture_ff/Q retains the designed 21 sinks; exceeds generic fanout target 10. All routed slew/capacitance checks pass.",
    remaining_signoff=[
        "Dense extracted delay-bin/PVT/mismatch and aperture calibration",
        "Shuttle pad/switch/source impedance and power-grid IR/EM",
        "Chip-level density/fill and current shuttle precheck",
    ],
    sources={p: sha(ROOT / p) for p in source_files},
    artifacts=copies,
    staged_views=staged,
)
(a.out / "verification.json").write_text(json.dumps(report, indent=2) + "\n")
print(f"PASS: {a.out}/verification.json")
