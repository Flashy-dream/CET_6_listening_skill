"""Command line entry point: python3 -m cet6guess "A" "B" "C" "D"."""

import argparse
import sys

from .rules import decide, score_chars


def main(argv=None):
    ap = argparse.ArgumentParser(
        prog="cet6guess",
        description="Pick a CET-6 listening answer from option text alone.",
    )
    ap.add_argument("options", nargs="*", metavar="OPTION",
                    help="four option strings, in A B C D order")
    ap.add_argument("--letters", nargs=4, metavar=("A", "B", "C", "D"),
                    help="the four letters, if they are not A-D")
    args = ap.parse_args(argv)

    if len(args.options) != 4:
        ap.print_help()
        print("\nerror: need exactly 4 options", file=sys.stderr)
        return 2

    labels = args.letters or ["A", "B", "C", "D"]
    opts = dict(zip(labels, [o.strip() for o in args.options]))

    pick, chars, steps = decide(opts, explain=True)

    print()
    print("character counts")
    widest = max(chars.values())
    for k in labels:
        bar = "#" * round(chars[k] / widest * 30)
        print(f"  {k}) {chars[k]:3d}  {bar}")

    print("\nreasoning")
    for i, s in enumerate(steps, 1):
        print(f"  {i}. {s}")

    print(f"\n-> pick {pick}")
    print("(44.3% hit rate -- a fallback, not a substitute for listening)")
    return 0


if __name__ == "__main__":
    sys.exit(main())