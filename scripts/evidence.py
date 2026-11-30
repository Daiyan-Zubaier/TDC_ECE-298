#!/usr/bin/env python3
"""Save a compact, reviewable evidence snapshot; never manufacture missing passes."""

import argparse
from datetime import datetime
import json
from pathlib import Path
import xml.etree.ElementTree as ET
from zoneinfo import ZoneInfo

from benches import defaults
from numerics import evaluate as numerical_checks
from simulate import VERIFICATION_SOURCES
from project import ROOT, digest, manifest


def digital_result(name):
    path = ROOT / f"test/results_{name}.xml"
    if not path.exists():
        return {"status": "NOT RUN"}
    tree = ET.parse(path)
    cases = tree.findall(".//testcase")
    failed = tree.findall(".//failure") + tree.findall(".//error")
    return {
        "status": "PASS" if cases and not failed else "FAIL",
        "tests": len(cases),
        "result_sha256": digest(path),
        "scope": "Functional protocol with explicit timing/VCTRL surrogates",
    }


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--require-complete", action="store_true")
    args = ap.parse_args()
    m = manifest()
    records = {}
    diagnostics = {}
    stale_verification = []
    electrical_environment = None
    for path in sorted((ROOT / "build/simulations").glob(" */result.json")):
        r = json.loads(path.read_text())
        if r["circuits"] != m["artifacts"]:
            continue
        if r.get("verification_sources") != VERIFICATION_SOURCES:
            stale_verification.append(r["name"])
            continue
        assert r["status"] == "PASS", r["name"]
        identity = {k: r[k] for k in ("pdk_models", "simulator_sha256")}
        if electrical_environment is None:
            electrical_environment = identity
        assert (
            identity == electrical_environment
        ), "Mixed PDK-model or simulator versions; regenerate a consistent result set"
        for suffix in ("raw", "dat"):
            assert digest(ROOT / r[suffix]["path"]) == r[suffix]["sha256"], r["name"]
        item = {
            k: r[k]
            for k in (
                "name",
                "status",
                "classification",
                "corner",
                "vdd",
                "temperature_c",
                "metadata",
                "deck_sha256",
                "max_step_ns",
                "verification_sources",
            )
        }
        item.update(
            {
                k: r[k]
                for k in (
                    "code",
                    "invalid",
                    "shots",
                    "captured_bits",
                    "core_energy_j",
                    "control_energy_j",
                    "core_high_a",
                    "core_idle_a",
                )
                if k in r
            }
        )
        # Retain measured stage/transition values in the compact checked-in
        # snapshot, while complete voltage arrays stay beside generated figures.
        measurements = r["measurements"]
        item["measurements"] = {
            k: v
            for k, v in measurements.items()
            if k.startswith(("tap", "slow", "fast"))
            or k in ("delay", "rise", "fall", "high", "low")
        }
        item["result_sha256"] = digest(path)
        (diagnostics if r["metadata"].get("diagnostic") else records)[r["name"]] = item

    required = {b.name for b in defaults()} | {
        "system_sequence",
        "system_repeat",
        "fine_repeat",
        "system_timeout",
        "system_late",
        "system_edge_settled",
        "system_aperture",
        "system_async_start",
        "system_short",
        "system_short_valid",
        "system_start_aperture",
    }
    required |= {
        f"system_fine_{v:.2f}".replace(".", "p") for v in (2.0, 2.2, 2.4, 2.6, 3.0)
    }
    missing = sorted(required - records.keys())
    nominal = {
        kind: sum(n.startswith(f"{kind}_typical_dense_") for n in records)
        for kind in ("fine", "medium")
    }
    quick = len(
        [
            n
            for n in records
            if n not in required
            and "dense_" not in n
            and records[n]["metadata"].get("kind") != "system"
        ]
    )
    numeric = numerical_checks({**records, **diagnostics})

    physical = {"status": "NOT RUN", "signoff": "NOT VALIDATED"}
    path = ROOT / "build/layout_audit/preservation.json"
    if path.exists():
        physical = json.loads(path.read_text())
        assert physical["circuit_artifacts"] == m["artifacts"]
        assert (
            digest(ROOT / "build/layout/latest/tt_um_daiyan_elisa_tdc.pnl.v")
            == physical["netlist_sha256"]
        )
        physical.update(status="PRESERVATION PASS", signoff="NOT VALIDATED")
        power_path = ROOT / "build/layout_audit/power.json"
        physical["power_connectivity"] = (
            json.loads(power_path.read_text())
            if power_path.exists()
            else {"status": "NOT RUN"}
        )
        if power_path.exists():
            assert (
                digest(ROOT / "build/layout/latest/tt_um_daiyan_elisa_tdc.odb")
                == physical["power_connectivity"]["odb_sha256"]
            )
        snapshot_path = ROOT / "build/layout_audit/snapshot_paths.json"
        physical["snapshot_paths"] = (
            json.loads(snapshot_path.read_text()) if snapshot_path.exists() else {}
        )
        physical["timing_audit"] = json.loads(
            (ROOT / "build/layout_audit/timing.json").read_text()
        )
        provenance_path = ROOT / "build/layout_audit/provenance.json"
        if provenance_path.exists():
            provenance = json.loads(provenance_path.read_text())
            for category in ("inputs", "outputs"):
                for name, expected in provenance[category].items():
                    assert (
                        digest(ROOT / name) == expected
                    ), f"Stale STA evidence: {name}"
            physical["timing_provenance"] = provenance
        metrics = json.loads(
            (ROOT / "build/layout/latest/or_metrics_out.json").read_text()
        )
        physical["placement"] = {
            k: metrics[k]
            for k in (
                "design__instance__count",
                "design__instance__area",
                "design__instance__utilization",
            )
        }
    digital = {n: digital_result(n) for n in ("rtl", "mapped", "placed", "native")}
    handshake_checked = all(
        shot.get("rearmed") and shot.get("busy_observed")
        for r in records.values()
        if r["metadata"].get("kind") == "system"
        for shot in r["shots"]
    )
    fine_precision_checked = all(
        r["max_step_ns"] <= 0.025
        for r in records.values()
        if r["metadata"].get("kind") == "system" and r["metadata"]["mode"] == 1
    )
    complete = (
        not missing
        and handshake_checked
        and fine_precision_checked
        and nominal == {"fine": 97, "medium": 81}
        and quick >= 240
        and all(digital[n]["status"] == "PASS" for n in ("rtl", "mapped", "placed"))
        and all(v["status"] == "PASS" for v in numeric.values())
        and physical["status"] == "PRESERVATION PASS"
        and physical.get("power_connectivity", {}).get("status") == "PASS"
        and len(physical.get("snapshot_paths", {})) == 3
        and bool(physical.get("timing_provenance"))
    )
    report = dict(
        date=datetime.now(ZoneInfo("America/Toronto")).isoformat(),
        status="PRELAYOUT REGRESSION COMPLETE" if complete else "PARTIAL EVIDENCE",
        source_manifest=m["sources"],
        generated_circuits=m["artifacts"],
        pdk=m["pdk"],
        electrical_environment=electrical_environment,
        digital=digital,
        transistor_count=len(records),
        required_missing=missing,
        verification_sources=VERIFICATION_SOURCES,
        stale_verification_excluded=stale_verification,
        every_system_shot_handshake_checked=handshake_checked,
        fine_transaction_maximum_step_checked=fine_precision_checked,
        dense_nominal_points=nominal,
        quick_characterization_points=quick,
        numerical_checks=numeric,
        physical=physical,
        cases=records,
        limitations=[
            "Ideal supplies/stimuli; no pad/package/routing extraction.",
            "No mismatch Monte Carlo, statistical metastability, or continuous aperture characterization.",
            "Full-system PVT matrix and dense FF/SS transfer grids were not run.",
            "A 1 ns external interval is missed and rejected at nominal conditions with a 100 ps maximum step; finer aperture convergence is pending and no guaranteed minimum interval is established.",
            "Mixed-mode sequence uses 100 ps maximum step for protocol coverage; its fine codes are excluded from precision transfer plots.",
            "VCTRL island is a placement reservation; DRC/LVS/routing/signoff incomplete.",
        ],
    )
    for name in ("fine_bin_brackets", "medium_bin_brackets", "system_reconstruction"):
        path = ROOT / f"reports/current/data/{name}.json"
        if path.exists():
            report[name] = json.loads(path.read_text())
    old_fine = ROOT / "build/numerical_audit/system_fine_100ps/result.json"
    if old_fine.exists():
        old = json.loads(old_fine.read_text())
        for key in ("dat", "raw"):
            old[key]["superseded_path"] = old[key]["path"]
            old[key]["path"] = old[key].pop("archived_path")
            assert digest(ROOT / old[key]["path"]) == old[key]["sha256"]
        report["superseded_fine_numerics"] = {
            "scope": "Original 100 ps full-core result; superseded for precision characterization after timestep sensitivity was detected.",
            "max_step_ns": old["max_step_ns"],
            "shots": old["shots"],
            "deck_sha256": old["deck_sha256"],
            "data": old["dat"],
            "raw": old["raw"],
        }
    (ROOT / "reports/refactor_validation.json").write_text(
        json.dumps(report, indent=2) + "\n"
    )
    print(f'{report["status"]}: {len(records)} electrical cases; missing {missing}')
    if args.require_complete and not complete:
        raise SystemExit(
            "Required evidence is incomplete; see reports/refactor_validation.json"
        )


if __name__ == "__main__":
    main()
