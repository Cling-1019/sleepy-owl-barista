"""A tiny sleepy owl barista in a cafe apron, one eye half-shut,
pouring steamed milk into a mug where a crooked heart appears.
Pure-stdlib rasterizer + PNG encoder, 1024x1024, entry.png to
MAKEFUN_OUTPUT_DIR or /output.
"""

import math
import os
import random
import struct
import zlib

W = H = 1024
buf = bytearray(W * H * 3)

FONT = {
    "A": ["01110", "10001", "10001", "11111", "10001", "10001", "10001"],
    "E": ["11111", "10000", "10000", "11110", "10000", "10000", "11111"],
    "L": ["10000", "10000", "10000", "10000", "10000", "10000", "11111"],
    "M": ["10001", "11011", "10101", "10101", "10001", "10001", "10001"],
    "U": ["10001", "10001", "10001", "10001", "10001", "10001", "01110"],
    "N": ["10001", "11001", "10101", "10011", "10001", "10001", "10001"],
    "O": ["01110", "10001", "10001", "10001", "10001", "10001", "01110"],
    "P": ["11110", "10001", "10001", "11110", "10000", "10000", "10000"],
    "S": ["01111", "10000", "10000", "01110", "00001", "00001", "11110"],
    "T": ["11111", "00100", "00100", "00100", "00100", "00100", "00100"],
    "Y": ["10001", "10001", "01010", "00100", "00100", "00100", "00100"],
    "Z": ["11111", "00001", "00010", "00100", "01000", "10000", "11111"],
    " ": ["00000"] * 7,
}


def px(x, y, rgb, alpha=1.0):
    if 0 <= x < W and 0 <= y < H:
        i = (y * W + x) * 3
        if alpha >= 1.0:
            buf[i], buf[i + 1], buf[i + 2] = rgb
        else:
            for k in range(3):
                buf[i + k] = int(buf[i + k] * (1 - alpha) + rgb[k] * alpha)


def rect(x0, y0, x1, y1, rgb):
    for y in range(max(0, y0), min(H, y1)):
        base = y * W * 3
        buf[base + max(0, x0) * 3: base + min(W, x1) * 3] = \
            bytes(rgb) * (min(W, x1) - max(0, x0))


def ellipse(cx, cy, rx, ry, rgb, alpha=1.0):
    for y in range(int(cy - ry), int(cy + ry) + 1):
        t = (y - cy) / ry
        if abs(t) > 1:
            continue
        dx = rx * math.sqrt(1 - t * t)
        for x in range(int(cx - dx), int(cx + dx) + 1):
            px(x, y, rgb, alpha)


def rrect(x0, y0, x1, y1, r, rgb):
    rect(x0 + r, y0, x1 - r, y1, rgb)
    rect(x0, y0 + r, x1, y1 - r, rgb)
    for cx, cy in [(x0 + r, y0 + r), (x1 - r, y0 + r),
                   (x0 + r, y1 - r), (x1 - r, y1 - r)]:
        ellipse(cx, cy, r, r, rgb)


def line(x0, y0, x1, y1, rgb, thick=6):
    steps = max(abs(x1 - x0), abs(y1 - y0), 1)
    for i in range(steps + 1):
        ellipse(x0 + (x1 - x0) * i / steps, y0 + (y1 - y0) * i / steps,
                thick / 2, thick / 2, rgb)


def text(cx, y, s, rgb, scale=6):
    w = len(s) * 6 * scale - scale
    x = cx - w // 2
    for ch in s:
        for gy, row in enumerate(FONT[ch]):
            for gx, bit in enumerate(row):
                if bit == "1":
                    rect(x + gx * scale, y + gy * scale,
                         x + (gx + 1) * scale, y + (gy + 1) * scale, rgb)
        x += 6 * scale


def heart(cx, cy, s, rgb, tilt=0.0):
    """A heart from two lobes and a tapered body, slightly crooked."""
    for y in range(int(cy - s), int(cy + s * 1.5)):
        for x in range(int(cx - s * 1.3), int(cx + s * 1.3)):
            dx = (x - cx) + tilt * (y - cy)
            dy = y - cy
            lobe = ((dx + s * 0.48) ** 2 + (dy + s * 0.25) ** 2 < (s * 0.55) ** 2
                    or (dx - s * 0.48) ** 2 + (dy + s * 0.25) ** 2 < (s * 0.55) ** 2)
            body = dy > -s * 0.3 and abs(dx) < s * (1.05 - (dy + s * 0.3) / (s * 1.8))
            if lobe or body:
                px(x, y, rgb)


def main():
    rng = random.Random(11)
    # Cafe: deep teal wall, warm counter, hanging lamps, menu board.
    rect(0, 0, W, H, (44, 84, 88))
    rect(0, 760, W, H, (122, 80, 52))
    rect(0, 760, W, 788, (150, 104, 68))
    for i in range(4):
        rect(0, 836 + i * 48, W, 840 + i * 48, (104, 66, 42))
    rrect(96, 110, 372, 330, 14, (58, 48, 44))
    rrect(112, 126, 356, 314, 10, (250, 244, 226))
    text(234, 146, "MENU", (120, 80, 52), scale=5)
    for i, wdt in enumerate([180, 140, 196, 120]):
        rect(140, 206 + i * 28, 140 + wdt, 214 + i * 28, (196, 176, 150))
    for lx in (560, 800):
        line(lx, 0, lx, 120, (30, 40, 44), 6)
        ellipse(lx, 168, 76, 52, (240, 196, 110), alpha=0.35)
        ellipse(lx, 150, 58, 40, (52, 52, 58))
        ellipse(lx, 176, 30, 18, (252, 220, 140))
    # Shelf of cups, right side.
    rect(700, 420, 960, 438, (92, 60, 40))
    for cx in (744, 828, 912):
        rrect(cx - 30, 372, cx + 30, 420, 8, (250, 246, 238))
        ellipse(cx + 38, 396, 12, 16, (250, 246, 238))

    # --- the owl ---------------------------------------------------
    brown, brown_d = (168, 116, 76), (138, 90, 56)
    cream, ink = (248, 232, 204), (48, 36, 28)
    ellipse(392, 806, 40, 16, (240, 176, 84))   # feet on the counter
    ellipse(512, 806, 40, 16, (240, 176, 84))
    ellipse(452, 560, 196, 252, brown)          # round body
    ellipse(452, 636, 132, 168, cream)          # belly
    for i in range(5):                          # belly scallops
        for j in range(3):
            ellipse(396 + j * 56 + (i % 2) * 26, 560 + i * 44,
                    20, 12, (232, 208, 172))
    # Ear tufts and face discs.
    for tx, flip in [(330, -1), (574, 1)]:
        for i in range(46):
            line(tx, 356, tx + flip * (18 + i // 3), 286 + i, brown_d, 9)
    ellipse(392, 428, 86, 92, cream)
    ellipse(512, 428, 86, 92, cream)
    # Left eye wide awake, right eye half-shut and drooping.
    ellipse(392, 428, 34, 40, ink)
    ellipse(380, 412, 11, 13, (255, 255, 255))
    ellipse(512, 440, 34, 26, ink)
    ellipse(512, 414, 40, 30, brown)            # heavy lid
    line(472, 442, 552, 442, brown_d, 8)        # lid line
    for lx in (486, 512, 538):                  # sleepy lashes
        line(lx, 444, lx - 4, 458, ink, 5)
    # Droopy brow over the sleepy eye, tiny beak, blush.
    line(462, 372, 556, 392, brown_d, 12)
    line(340, 384, 440, 372, brown_d, 12)
    ellipse(452, 486, 26, 18, (240, 160, 70))
    ellipse(452, 478, 26, 10, (248, 184, 96))
    ellipse(330, 496, 26, 15, (240, 150, 130), alpha=0.75)
    ellipse(574, 496, 26, 15, (240, 150, 130), alpha=0.75)
    # Little nightcap flopped over one tuft, because night shift.
    ellipse(560, 322, 74, 40, (96, 110, 196))
    ellipse(628, 356, 40, 52, (96, 110, 196))
    ellipse(640, 410, 22, 22, (250, 242, 220))
    rect(492, 338, 624, 366, (250, 242, 220))

    # Apron: teal bib, straps, pocket with a spoon.
    rrect(356, 560, 548, 796, 36, (64, 150, 148))
    rect(356, 560, 548, 596, (50, 124, 124))
    line(380, 560, 404, 496, (50, 124, 124), 20)
    line(524, 560, 500, 496, (50, 124, 124), 20)
    rrect(404, 676, 500, 764, 14, (50, 124, 124))
    line(478, 676, 496, 624, (196, 202, 210), 10)
    ellipse(500, 614, 14, 18, (196, 202, 210))
    heart(452, 632, 22, (250, 242, 220))

    # Left wing resting, right wing raised with the milk pitcher.
    ellipse(272, 620, 52, 130, brown_d)
    line(596, 600, 716, 500, brown_d, 64)
    ellipse(724, 496, 40, 40, brown)
    # Steel pitcher, tilted, spout toward the mug.
    rrect(700, 400, 812, 512, 20, (188, 196, 206))
    rrect(700, 400, 812, 436, 16, (220, 226, 234))
    ellipse(818, 448, 20, 44, (188, 196, 206))   # handle side
    for i in range(30):                          # spout wedge
        rect(668 + i, 428 + i // 2, 706, 442 + i // 2, (188, 196, 206))

    # The mug on the counter, big and red.
    ellipse(690, 792, 128, 22, (90, 58, 38))     # saucer shadow
    ellipse(690, 784, 122, 20, (250, 246, 238))
    rrect(596, 648, 784, 788, 26, (216, 84, 66))
    ellipse(806, 716, 34, 48, (216, 84, 66))     # handle
    ellipse(806, 716, 18, 30, (44, 84, 88))
    ellipse(690, 652, 94, 26, (140, 90, 54))     # coffee surface
    ellipse(690, 650, 94, 24, (160, 108, 66))
    # Milk stream from spout to mug, wobbling slightly.
    for i in range(190):
        t = i / 190
        x = 676 - 6 * t + int(4 * math.sin(t * 9))
        ellipse(x, 446 + i, 5, 5, (252, 248, 238))
    ellipse(668, 648, 26, 9, (252, 248, 238))    # splash pool
    # The crooked heart, tilted like it was poured half-asleep.
    heart(700, 646, 34, (252, 248, 238), tilt=0.35)
    # Steam curls and a sleepy Z drifting up.
    for sx in (640, 724):
        for i in range(90):
            x = sx + int(16 * math.sin(i / 90 * math.pi * 2))
            ellipse(x, 612 - i, 6, 6, (230, 240, 240), alpha=0.55)
    text(668, 300, "Z", (180, 220, 226), scale=7)
    text(724, 246, "Z", (180, 220, 226), scale=5)

    # Scattered beans on the counter.
    for _ in range(26):
        bx, by = rng.randint(80, 960), rng.randint(800, 880)
        ellipse(bx, by, 13, 9, (96, 58, 36))
        line(bx - 9, by, bx + 9, by, (66, 38, 24), 3)

    text(512, 918, "ONE SLEEPY LATTE", (250, 232, 196), scale=7)

    out = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    os.makedirs(out, exist_ok=True)
    raw = b"".join(b"\x00" + bytes(buf[y * W * 3:(y + 1) * W * 3])
                   for y in range(H))

    def chunk(tag, data):
        c = struct.pack(">I", len(data)) + tag + data
        return c + struct.pack(">I", zlib.crc32(tag + data) & 0xFFFFFFFF)

    png = (b"\x89PNG\r\n\x1a\n"
           + chunk(b"IHDR", struct.pack(">IIBBBBB", W, H, 8, 2, 0, 0, 0))
           + chunk(b"IDAT", zlib.compress(raw, 9))
           + chunk(b"IEND", b""))
    with open(os.path.join(out, "entry.png"), "wb") as fh:
        fh.write(png)
    print("entry.png", len(png), "bytes")


if __name__ == "__main__":
    main()
