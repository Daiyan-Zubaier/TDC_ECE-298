#!/usr/bin/env python3
"""Collect five verified transaction decks with an explicit fine operating point.

This reads successful per-case results; it never changes a measured result or
replaces a failed assertion. The original-bias fine result remains a diagnostic.
"""

import argparse
import json
from pathlib import Path

from project import ROOT, digest


def verified_sources(*directories):
    sources = {}
    for directory in directories:
        for path, expected in json.loads(
            (directory / "execution_sources.json").read_text()
        ).items():
            assert path not in sources or sources[path] == expected, path
            assert digest(ROOT / path) == expected, path
            sources[path] = expected
    return sources


def verified_case(directory, name):
    case_dir = directory / name
    result = json.loads((case_dir / "result.json").read_text())
    inputs = json.loads((case_dir / "routed_inputs.json").read_text())
    assert result["status"] == inputs["status"] == "PASS", (directory, name)
    assert result["routed_circuit_sha256"] == inputs["circuit_sha256"]
    assert digest(case_dir / (name + ".spice")) == result["deck_sha256"]
    for suffix in ("raw", "dat"):
        assert digest(case_dir / (name + "." + suffix)) == result[suffix]["sha256"]
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--protocol", type=Path, required=True)
    parser.add_argument("--fine", type=Path, required=True)
    parser.add_argument("--out", type=Path, required=True)
    args = parser.parse_args()
    sources = verified_sources(args.protocol, args.fine)
    selected = [
        (args.protocol, "routed_external"),
        (args.fine, "routed_fine"),
        (args.protocol, "routed_repeat"),
        (args.protocol, "routed_timeout"),
        (args.fine, "routed_fine_half"),
    ]
    results = [verified_case(directory, name) for directory, name in selected]
    assert len({r["routed_circuit_sha256"] for r in results}) == 1
    by_name = {r["name"]: r for r in results}
    for name in ("routed_external", "routed_fine", "routed_repeat", "routed_fine_half"):
        assert all(
            s["flags"] == 1 and not s["snapshot_invalid"] for s in by_name[name]["shots"]
        ), name
    fine, half = by_name["routed_fine"], by_name["routed_fine_half"]
    assert fine["metadata"]["vctrl"] == half["metadata"]["vctrl"]
    assert fine["max_step_ns"] == half["max_step_ns"] * 2
    assert fine["shots"] == half["shots"]
    diagnostic = verified_case(args.protocol, "routed_fine")
    assert diagnostic["routed_circuit_sha256"] == fine["routed_circuit_sha256"]
    args.out.mkdir(parents=True, exist_ok=False)
    for directory, name in selected:
        (args.out / name).symlink_to((directory / name).resolve())
    (args.out / "original_bias_fine").symlink_to((args.protocol / "routed_fine").resolve())
    (args.out / "execution_sources.json").write_text(json.dumps(sources, indent=2) + "\n")
    (args.out / "verification.json").write_text(
        json.dumps(
            dict(
                status="PASS",
                scope="Five independently verified complete transactions; fine bias selected explicitly",
                fine_bias_v=fine["metadata"]["vctrl"],
                runs=results,
                original_bias_fine_diagnostic=diagnostic,
                selected_case_directories={
                    name: str((directory / name).resolve()) for directory, name in selected
                },
                collector_sha256=digest(Path(__file__)),
            ),
            indent=2,
        )
        + "\n"
    )
    print(
        f'PASS: five complete transactions, fine bias {fine["metadata"]["vctrl"]:g} V; original-bias diagnostic retained'
    )


if __name__ == "__main__":
    main()
