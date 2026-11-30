# Author: Alan (AIF31).
# A picture of one frame, worked out in Python from drawcon's and hud_layer's rules and the
# sprite data in proyecto_final/sprites/. It is a model for the study guide, not a screen
# capture: the HDL is the reference.
from pathlib import Path

import numpy as np

SPRITES = Path(__file__).resolve().parents[3] / "proyecto_final" / "sprites"


def _coe(name):
    text = (SPRITES / name).read_text()
    words = text.split("vector=")[1].replace(";", "").replace(",", " ").split()
    return np.array([int(w, 16) for w in words], dtype=np.int32)


def _rgb(c):
    """RGB444 integer(s) to 8-bit RGB."""
    c = np.asarray(c)
    return np.stack([((c >> 8) & 15) * 17, ((c >> 4) & 15) * 17, (c & 15) * 17], axis=-1)


BIKE = _coe("bike_synth.coe")          # 32 x 32, pointing up, word = row * 32 + column
REWARD = _coe("reward_neon.coe")       # words 0-255 the +1 gem, 256-511 the +3 star
SUN = np.array([int(l, 16) for l in (SPRITES / "sun_rows.mem").read_text().split()], dtype=np.int64)
ICONS = np.array([int(l, 16) for l in (SPRITES / "hud_icons.mem").read_text().split()], dtype=np.int64)

# sevenseg: segments a..g lit for 0-9 (bit 0 = a).
SEVENSEG = {0: 0b0111111, 1: 0b0000110, 2: 0b1011011, 3: 0b1001111, 4: 0b1100110,
            5: 0b1101101, 6: 0b1111101, 7: 0b0000111, 8: 0b1111111, 9: 0b1101111}


def sprite_address(heading, ax, ay):
    """drawcon's address for heading 0 up, 1 right, 2 down, 3 left (5-bit ax, ay)."""
    nx, ny = 31 - ax, 31 - ay
    if heading == 0:
        return ay * 32 + ax
    if heading == 1:
        return nx * 32 + ay
    if heading == 2:
        return ny * 32 + nx
    return ax * 32 + ny


def render(points=(7, 4), lives=(3, 2), frame=8, bikes=None, trails=None, rewards=None):
    """One 1280 x 800 frame as an (800, 1280, 3) uint8 array."""
    if bikes is None:   # (cx, cy, heading) for P1 and P2
        bikes = [(30, 20, 0), (50, 33, 2)]
    if trails is None:  # Cells of each Trail, heads not included
        trails = [[(x, 27) for x in range(20, 31)] + [(30, y) for y in range(21, 27)],
                  [(x, 27) for x in range(50, 60)] + [(50, y) for y in range(28, 33)]]
    if rewards is None:  # (cx, cy, slot): the first Prepare with the fixed test seed
        rewards = [(39, 32, 0), (10, 9, 1), (1, 12, 2)]

    y, x = np.mgrid[0:800, 0:1280]
    out = np.zeros((800, 1280), dtype=np.int32)

    # Empty Arena: sky bands, sun, grid glow and grid line (lowest first).
    level = ((y - 64) >> 7) & 15
    out[:] = (level << 8) | (level + 1)
    rows = SUN[np.clip(y - 272, 0, 320)]
    lit = ((rows >> 20) & 1) == 1
    hw = (rows >> 12) & 255
    sun = (y >= 272) & (y <= 592) & lit & (x >= 640 - hw) & (x < 640 + hw)
    out = np.where(sun, rows & 0xFFF, out)
    glow = np.isin(x & 31, [1, 31]) | np.isin(y & 31, [1, 31])
    out = np.where(glow, ((level + 3) << 8) | (level + 4), out)
    pulse = [0x818, 0xA2C, 0xD2E, 0xA2C][(frame >> 3) & 3]
    out = np.where(((x & 31) == 0) | ((y & 31) == 0), pulse, out)

    # Arena codes: Trails, then Rewards (they sit above the Trails).
    cx, cy = x >> 4, y >> 4
    stripe = ((x + y - 2 * frame) & 63) < 6
    for p, cells in enumerate(trails):
        mask = np.zeros_like(out, dtype=bool)
        for (tx, ty) in cells:
            mask |= (cx == tx) & (cy == ty)
        base, light = (0x0DF, 0xCFF) if p == 0 else (0xF80, 0xFEC)
        out = np.where(mask, np.where(stripe, light, base), out)
    for (rx, ry, slot) in rewards:
        word = REWARD[(256 if slot == 2 else 0) + (y & 15) * 16 + (x & 15)]
        tint = 0x3F9 if slot == 2 else 0xFE3
        word = np.where(word == 0x0F0, tint, word)
        mask = (cx == rx) & (cy == ry) & (word != 0)
        out = np.where(mask, word, out)

    # Bikes: 32 x 32 box from 8 px up and left of the Cell; 000 is transparent.
    for p in (1, 0):  # Bike 1 above Bike 2
        bx, by, heading = bikes[p]
        px, py = bx * 16, by * 16
        inside = (x >= px - 8) & (x < px + 24) & (y >= py - 8) & (y < py + 24)
        ax, ay = (x - px + 8) & 31, (y - py + 8) & 31
        addr = np.vectorize(lambda a, b: sprite_address(heading, a, b))(ax, ay)
        word = BIKE[addr]
        word = np.where(word == 0x0F0, 0x0DF if p == 0 else 0xF80, word)
        out = np.where(inside & (word != 0), word, out)

    # HUD band: black, Points as segment digits, Lives as diamonds.
    hud = np.zeros_like(out)
    def digit(x0, value, colour):
        col, row = (x - x0) >> 1, (y - 21) >> 1
        box = (x >= x0) & (x < x0 + 16) & (y >= 21) & (y < 53)
        mid, left, right = (col >= 1) & (col <= 6), col <= 1, col >= 6
        segs = [mid & (row <= 1), right & (row >= 1) & (row <= 7), right & (row >= 8) & (row <= 14),
                mid & (row >= 14), left & (row >= 8) & (row <= 14), left & (row >= 1) & (row <= 7),
                mid & ((row == 7) | (row == 8))]
        on = np.zeros_like(box)
        for i, s in enumerate(segs):
            if (SEVENSEG[value] >> i) & 1:
                on |= s
        return np.where(box & on, colour, 0)
    def icon(x0, k, colour):
        box = (x >= x0) & (x < x0 + 16) & (y >= 29) & (y < 45)
        bits = ICONS[np.clip(k * 16 + (y - 29), 0, 63)]
        on = ((bits >> np.clip(x - x0, 0, 15)) & 1) == 1
        return np.where(box & on, colour, 0)
    (p1, p2), (l1, l2) = points, lives
    for x0, v in ((24, p1 // 10), (44, p1 % 10)):
        hud |= digit(x0, v, 0x0DF)
    for x0, v in ((1220, p2 // 10), (1240, p2 % 10)):
        hud |= digit(x0, v, 0xF80)
    for k, x0 in enumerate((68, 88, 108)):
        hud |= icon(x0, 0 if k < l1 else 1, 0x0DF)
    for k, x0 in enumerate((1156, 1176, 1196)):
        hud |= icon(x0, 0 if k < l2 else 1, 0xF80)
    out = np.where(y < 64, hud, out)

    # Walls (16 px) and the 10 px border, both white, above everything.
    wall = (((x < 16) | (x >= 1264)) & (y >= 64)) | ((y >= 64) & (y < 80)) | (y >= 784)
    border = (x < 10) | (x >= 1270) | (y < 10) | (y >= 790)
    out = np.where(wall | border, 0xFFF, out)
    return _rgb(out).astype(np.uint8)


if __name__ == "__main__":
    from PIL import Image
    Image.fromarray(render()).save(Path(__file__).with_name("frame_model.png"))
