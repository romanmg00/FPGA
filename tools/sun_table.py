#!/usr/bin/env python3
"""Generate the 321-row lookup table for the synthwave sun (sun_rows_roman.mem).

Each line is one 21-bit word in hex {lit[0], hw[7:0], color[11:0]} for rows
y = 272..592 (circle centred at (640, 432) with radius 160).

Usage (from FPGA/ repo root):
    python3 tools/sun_table.py
"""

import argparse
import math
import os

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DEFAULT_OUT = os.path.join(ROOT, "proyecto_final", "sprites", "sun_rows_roman.mem")

CY = 432
R = 160
Y_MIN = CY - R  # 272
Y_MAX = CY + R  # 592


def build_rows() -> list[int]:
    words = []
    for y in range(Y_MIN, Y_MAX + 1):
        dy = y - CY
        hw = math.isqrt(R * R - dy * dy)
        stripe = (dy >= 0) and ((dy % 16) < ((dy // 16) % 16))
        lit = 0 if stripe else 1
        band = (y - Y_MIN) // 32
        color = (0xF << 8) | ((0xF - band) << 4) | band
        word = (lit << 20) | (hw << 12) | color
        words.append(word)
    return words


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument(
        "out",
        nargs="?",
        default=DEFAULT_OUT,
        help="output .mem path (default: proyecto_final/sprites/sun_rows_roman.mem)",
    )
    args = parser.parse_args()

    words = build_rows()
    os.makedirs(os.path.dirname(os.path.abspath(args.out)), exist_ok=True)
    with open(args.out, "w", newline="\n") as f:
        for w in words:
            f.write(f"{w:06x}\n")

    print(f"wrote {len(words)} rows to {args.out}")


if __name__ == "__main__":
    main()
