"""Protect manual layout work and explicitly selected macro integration files."""

import json
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]


class LayoutPreparation(unittest.TestCase):
    def setUp(self):
        if not (ROOT / "tt/tech.py").is_file():
            self.skipTest(
                "Pinned Tiny Tapeout support tools unavailable; run make setup for physical-flow preparation tests"
            )
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name)
        for directory in ("scripts", "src", "layout/tdc_vcd"):
            (self.root / directory).mkdir(parents=True)
        for file in (
            "scripts/prepare_analog_layout.py",
            "src/config.json",
            "info.yaml",
        ):
            shutil.copy(ROOT / file, self.root / file)
        (self.root / "tt").symlink_to((ROOT / "tt").resolve(), target_is_directory=True)
        self.macro = self.root / "layout/tdc_vcd"

    def prepare(self):
        return subprocess.run(
            [sys.executable, str(self.root / "scripts/prepare_analog_layout.py")],
            capture_output=True,
            text=True,
        )

    def test_preserves_manual_files(self):
        for name in ("tdc_vcd.lef", "tdc_vcd.lib", "README.md", "placement.cfg"):
            (self.macro / name).write_text("user work: " + name)
        before = {p: p.read_bytes() for p in self.macro.iterdir()}
        result = self.prepare()
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(before, {p: p.read_bytes() for p in self.macro.iterdir()})

    def test_custom_views_selected_without_overwrite(self):
        manifest = {"module": "tdc_vcd"}
        for kind in ("lef", "gds", "lib", "spice", "placement"):
            path = self.macro / ("reviewed." + kind)
            path.write_text("test-only view; never used for fabrication")
            manifest[kind] = str(path.relative_to(self.root))
        (self.macro / "macro.json").write_text(json.dumps(manifest))
        result = self.prepare()
        self.assertEqual(result.returncode, 0, result.stderr)
        config = json.loads((self.root / "src/config_merged.json").read_text())
        self.assertEqual(config["EXTRA_GDS"], ["dir::../layout/tdc_vcd/reviewed.gds"])
        self.assertEqual(
            config["EXTRA_SPICE_MODELS"], ["dir::../layout/tdc_vcd/reviewed.spice"]
        )
        self.assertFalse((self.macro / "tdc_vcd.lef").exists())

    def test_missing_selected_file_fails(self):
        (self.macro / "macro.json").write_text(
            json.dumps({"module": "tdc_vcd", "lef": "missing.lef"})
        )
        result = self.prepare()
        self.assertNotEqual(result.returncode, 0)
        self.assertIn("nonempty file", result.stderr)
        self.assertFalse((self.root / "src/config_merged.json").exists())


if __name__ == "__main__":
    unittest.main()
