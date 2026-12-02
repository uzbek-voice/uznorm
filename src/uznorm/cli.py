"""Buyruq qatori: ``uznorm "matn"`` yoki ``cat fayl.txt | uznorm --mode wer``."""

from __future__ import annotations

import argparse
import sys

from . import normalize, normalize_for_wer, words_to_digits
from .numbers import expand_numbers

MODES = {
    "clean": lambda t, a: normalize(t, apostrophe=a),
    "wer": lambda t, a: normalize_for_wer(t, apostrophe=a),
    "itn": lambda t, a: words_to_digits(normalize(t, apostrophe=a)),
    "tn": lambda t, a: expand_numbers(normalize(t, apostrophe=a), style=a),
}


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(prog="uznorm", description="O'zbek matnini normalizatsiya qilish")
    parser.add_argument("text", nargs="*", help="matn (berilmasa stdin'dan qatorma-qator o'qiladi)")
    parser.add_argument(
        "--mode",
        choices=sorted(MODES),
        default="clean",
        help="clean: tozalash; wer: baholash uchun; tn: raqam->so'z; itn: so'z->raqam",
    )
    parser.add_argument("--ascii", action="store_true", help="apostroflarni ASCII (') shaklda chiqarish")
    args = parser.parse_args(argv)

    fn = MODES[args.mode]
    style = "ascii" if args.ascii else "unicode"
    if args.text:
        print(fn(" ".join(args.text), style))
    else:
        for line in sys.stdin:
            print(fn(line.rstrip("\n"), style))
    return 0


if __name__ == "__main__":  # pragma: no cover
    raise SystemExit(main())
