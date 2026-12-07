#!/usr/bin/env python3
"""Compatibility entry point for routed transactions with an explicit VCTRL bias."""

from simulate_routed import main


if __name__ == "__main__":
    main(require_bias=True)
