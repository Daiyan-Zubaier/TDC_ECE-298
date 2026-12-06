#!/usr/bin/env python3
"""Run the unchanged routed transaction suite at an explicit VCTRL bias.

Remaining arguments are passed to simulate_routed.py. This sets a testbench
supply voltage; it does not establish an allowed external pad voltage.
"""

import json
from project import ROOT, digest
import simulate_routed

SOURCES = (
    "scripts/simulate_routed.py",
    "scripts/simulate.py",
    "scripts/benches.py",
    "scripts/export_routed_spice.py",
    "scripts/simulate_routed_bias.py",
)


def main():
    parser = simulate_routed.argument_parser(description=__doc__)
    parser.add_argument("--bias", type=float, required=True)
    args = parser.parse_args()
    assert args.bias > 0

    hashes = {name: digest(ROOT / name) for name in SOURCES}
    try:
        simulate_routed.run_suite(args, bias=args.bias)
    finally:
        if args.out.exists():
            source_record = args.out / "execution_sources.json"
            source_record.write_text(json.dumps(hashes, indent=2) + "\n")


if __name__ == "__main__":
    main()
