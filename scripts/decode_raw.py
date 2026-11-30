#!/usr/bin/env python3
"""External calibration only. Call after DONE=1, BUSY=0, ERROR=0."""
import argparse
import json
import math
from pathlib import Path


def checked_word(word):
    if not isinstance(word, int) or not 0 <= word <= 255:
        raise ValueError("Raw result must fit in one byte")


def decode_medium(word, medium_ps, offset_ps=0, period_ps=20000):
    checked_word(word)
    if not 1 <= word >> 4 <= 15:
        raise ValueError("External coarse field must be 1..15")
    if (
        not all(math.isfinite(x) for x in (medium_ps, offset_ps, period_ps))
        or medium_ps <= 0
        or period_ps <= 0
    ):
        raise ValueError("Clock period and medium scale must be finite and positive")
    return (word >> 4) * period_ps - (word & 15) * medium_ps + offset_ps


def decode_lut(word, delays_ps, mode="external", offset_ps=0, period_ps=20000):
    checked_word(word)
    if mode not in ("external", "fine"):
        raise ValueError("Mode must be external or fine")
    if not math.isfinite(offset_ps) or not math.isfinite(period_ps) or period_ps <= 0:
        raise ValueError("Offset must be finite; period must be finite and positive")
    size = 16 if mode == "external" else 13
    if len(delays_ps) != size or not all(math.isfinite(x) for x in delays_ps):
        raise ValueError(f"{mode} lookup table must contain {size} finite values in ps")
    if any(a > b for a, b in zip(delays_ps, delays_ps[1:])):
        raise ValueError("Calibration table must follow increasing physical code order")
    if mode == "fine":
        if word > 12:
            raise ValueError("Fine result must be 0000FFFF with F=0..12")
        return delays_ps[word] + offset_ps
    if not 1 <= word >> 4 <= 15:
        raise ValueError("External coarse field must be 1..15")
    return (word >> 4) * period_ps - delays_ps[word & 15] + offset_ps


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("word", type=lambda s: int(s, 0))
    ap.add_argument("--mode", choices=("external", "fine"), default="external")
    group = ap.add_mutually_exclusive_group(required=True)
    group.add_argument(
        "--medium-ps", type=float, help="externally measured linear medium spacing"
    )
    group.add_argument(
        "--lut",
        type=Path,
        help="JSON array of 16 medium or 13 fine bin representative delays in ps",
    )
    ap.add_argument("--offset-ps", type=float, default=0)
    ap.add_argument("--period-ps", type=float, default=20000)
    args = ap.parse_args()
    try:
        if args.lut:
            result = decode_lut(
                args.word,
                json.loads(args.lut.read_text()),
                args.mode,
                args.offset_ps,
                args.period_ps,
            )
        else:
            if args.mode != "external":
                ap.error(
                    "Fine time reconstruction requires an externally measured --lut"
                )
            if not 1 <= args.word >> 4 <= 15:
                ap.error(
                    "External coarse field must be 1..15; check DONE and ERROR first"
                )
            result = decode_medium(
                args.word, args.medium_ps, args.offset_ps, args.period_ps
            )
    except (ValueError, OSError) as e:
        ap.error(str(e))
    print(f"{result:g} ps")


if __name__ == "__main__":
    main()
