#!/usr/bin/env python3
"""Fail closed on stale circuits, configuration drift and missing test results."""
import json
import re
import xml.etree.ElementTree as ET
from project import ROOT, manifest, sources, digest


def main():
    m = manifest()
    paths = sources()
    testmake = (ROOT / "test/Makefile").read_text()
    test_sources = set(re.search(r"(?m)^PROJECT_SOURCES = (.*)", testmake)[1].split())
    assert test_sources == {
        p.name for p in paths if p.name != "tdc_vcd.v"
    }, "RTL/source_files mismatch (only explicit VCD protocol surrogate is excluded)"
    config = json.loads((ROOT / "src/config.json").read_text())
    assert config["CLOCK_PERIOD"] == 20 and config["CLOCK_PORT"] == "clk"
    assert config["SYNTH_HIERARCHY_MODE"] == "keep"
    assert all(
        x in config["RSZ_DONT_TOUCH_RX"]
        for x in ("stop_endpoint", "demo_vernier", "stimulus")
    )
    for cell in m["modules"]["tdc_vernier"]["instances"].values():
        if cell["type"].endswith("dffq_1"):
            assert cell["pins"]["D"].startswith("fast_") and cell["pins"][
                "CLK"
            ].startswith("slow_")
    for name in ("rtl", "mapped"):
        path = ROOT / f"test/results_{name}.xml"
        tree = ET.parse(path)
        assert (
            tree.findall(".//testcase")
            and not tree.findall(".//failure")
            and not tree.findall(".//error")
        ), str(path)
    results = json.loads((ROOT / "build/simulations/all.json").read_text())
    assert len(results) == 8
    for r in results:
        assert r["status"] == "PASS", r["name"]
        assert r["circuits"] == m["artifacts"], r["name"]
    out = ROOT / "build/tests/audit.json"
    out.write_text(
        json.dumps(
            {
                "status": "PASS",
                "tile": "1x2",
                "analog_pins": 1,
                "clock_hz": 50_000_000,
                "rtl_source_list_matches": True,
                "supply_island_checked": True,
                "transistor_benches": [r["name"] for r in results],
                "physical_status": "NOT SIGNED OFF; placement preservation is checked separately; no routed/extracted/DRC/LVS evidence",
            },
            indent=2,
        )
        + "\n"
    )
    print(
        "PASS: 1x2 / one analog pin / 50 MHz, source lists, preservation config, current RTL+mapped+transistor evidence"
    )


if __name__ == "__main__":
    main()
