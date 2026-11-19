#!/usr/bin/env python3
"""Host-side conversion of the raw byte; check DONE/ERROR before calling."""
import argparse


def decode_medium(word, medium_ps, offset_ps=0, period_ps=20000):
    if not 0 <= word <= 255:
        raise ValueError('Raw result must fit in one byte')
    return (word >> 4) * period_ps - (word & 15) * medium_ps + offset_ps


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('word', type=lambda s: int(s, 0), help='raw byte, e.g. 0x35')
    parser.add_argument('--medium-ps', type=float, required=True, help='externally calibrated medium bin width')
    parser.add_argument('--offset-ps', type=float, default=0)
    parser.add_argument('--period-ps', type=float, default=20000)
    args = parser.parse_args()
    print(f'{decode_medium(args.word, args.medium_ps, args.offset_ps, args.period_ps):g} ps')


if __name__ == '__main__':
    main()
