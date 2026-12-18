#!/usr/bin/env python3
"""World's Worst Alarm Clock: Wake the Cat.

Pure-stdlib procedural cartoon. A twin-bell alarm clock rings, screams
and shoves with its whole body against a giant orange cat that sleeps
on, one paw lazily holding the clock off. No text anywhere in the image.
Writes a 1024x1024 PNG to $OUTPUT_DIR/entry.png (or $MAKEFUN_OUTPUT_DIR,
default /output).
"""
import math
import os
import struct
import zlib

W = H = 1024
SS = 2  # supersampling factor for anti-aliasing
SW, SH = W * SS, H * SS

# palette
INK = (38, 30, 46)
NIGHT = (32, 42, 84)
NIGHT2 = (52, 66, 118)
MOON = (250, 231, 160)
RUG = (94, 58, 110)
RUG2 = (122, 76, 138)
BED = (240, 236, 224)
CAT = (244, 140, 44)
CAT_D = (214, 104, 28)
CAT_L = (255, 190, 96)
CREAM = (255, 238, 205)
PINK = (247, 145, 160)
RED = (216, 48, 56)
RED_D = (168, 30, 44)
FACE = (255, 250, 235)
GOLD = (250, 196, 64)
GREY = (120, 124, 140)
WHITE = (255, 255, 255)


class Canvas:
    def __init__(self):
        self.buf = bytearray(SW * SH * 3)

    def _row(self, y, x0, x1, color):
        if y < 0 or y >= SH:
            return
        x0 = max(0, x0)
        x1 = min(SW - 1, x1)
        if x1 < x0:
            return
        i = (y * SW + x0) * 3
        n = x1 - x0 + 1
        self.buf[i:i + n * 3] = bytes(color) * n

    def fill(self, color):
        self.buf[:] = bytes(color) * (SW * SH)

    def rect(self, x, y, w, h, color):
        x, y, w, h = [int(v * SS) for v in (x, y, w, h)]
        for yy in range(y, y + h):
            self._row(yy, x, x + w - 1, color)

    def ellipse(self, cx, cy, rx, ry, color, rot=0.0):
        cx, cy, rx, ry = cx * SS, cy * SS, rx * SS, ry * SS
        if rot == 0.0:
            y0, y1 = int(cy - ry), int(cy + ry)
            for y in range(y0, y1 + 1):
                t = (y - cy) / ry
                if abs(t) > 1:
                    continue
                dx = rx * math.sqrt(1 - t * t)
                self._row(y, int(cx - dx), int(cx + dx), color)
            return
        # rotated ellipse: solve quadratic per scanline
        c, s = math.cos(rot), math.sin(rot)
        ext = math.sqrt((rx * c) ** 2 + (ry * s) ** 2)
        yext = math.sqrt((rx * s) ** 2 + (ry * c) ** 2)
        # local coords: u = c*dx + s*dy ; v = -s*dx + c*dy
        # (u/rx)^2 + (v/ry)^2 = 1  -> quadratic in dx
        a = (c / rx) ** 2 + (s / ry) ** 2
        for y in range(int(cy - yext), int(cy + yext) + 1):
            dy = y - cy
            b = 2 * dy * (c * s / rx ** 2 - s * c / ry ** 2)
            cc = (s * dy / rx) ** 2 + (c * dy / ry) ** 2 - 1
            disc = b * b - 4 * a * cc
            if disc < 0:
                continue
            sq = math.sqrt(disc)
            x_lo = cx + (-b - sq) / (2 * a)
            x_hi = cx + (-b + sq) / (2 * a)
            self._row(y, int(x_lo), int(x_hi), color)

    def circle(self, cx, cy, r, color):
        self.ellipse(cx, cy, r, r, color)

    def polygon(self, pts, color):
        pts = [(x * SS, y * SS) for x, y in pts]
        ys = [p[1] for p in pts]
        for y in range(int(min(ys)), int(max(ys)) + 1):
            xs = []
            n = len(pts)
            for i in range(n):
                x1, y1 = pts[i]
                x2, y2 = pts[(i + 1) % n]
                if y1 == y2:
                    continue
                if (y1 <= y < y2) or (y2 <= y < y1):
                    xs.append(x1 + (y - y1) * (x2 - x1) / (y2 - y1))
            xs.sort()
            for i in range(0, len(xs) - 1, 2):
                self._row(y, int(xs[i]), int(xs[i + 1]), color)

    def line(self, x1, y1, x2, y2, width, color):
        # capsule: quad + round caps
        dx, dy = x2 - x1, y2 - y1
        ln = math.hypot(dx, dy) or 1
        nx, ny = -dy / ln * width / 2, dx / ln * width / 2
        self.polygon([(x1 + nx, y1 + ny), (x2 + nx, y2 + ny),
                      (x2 - nx, y2 - ny), (x1 - nx, y1 - ny)], color)
        self.circle(x1, y1, width / 2, color)
        self.circle(x2, y2, width / 2, color)

    def arc(self, cx, cy, rx, ry, a0, a1, width, color):
        steps = max(24, int(abs(a1 - a0) * 60))
        prev = None
        for i in range(steps + 1):
            a = a0 + (a1 - a0) * i / steps
            p = (cx + rx * math.cos(a), cy + ry * math.sin(a))
            if prev:
                self.line(prev[0], prev[1], p[0], p[1], width, color)
            prev = p

    def downsample_png(self):
        raw = bytearray()
        buf = self.buf
        stride = SW * 3
        for y in range(H):
            raw.append(0)
            r0 = (2 * y) * stride
            r1 = r0 + stride
            row = bytearray(W * 3)
            for x in range(W):
                i0 = r0 + x * 6
                i1 = r1 + x * 6
                j = x * 3
                row[j] = (buf[i0] + buf[i0 + 3] + buf[i1] + buf[i1 + 3]) >> 2
                row[j + 1] = (buf[i0 + 1] + buf[i0 + 4] + buf[i1 + 1] + buf[i1 + 4]) >> 2
                row[j + 2] = (buf[i0 + 2] + buf[i0 + 5] + buf[i1 + 2] + buf[i1 + 5]) >> 2
            raw += row
        def chunk(tag, data):
            c = struct.pack(">I", len(data)) + tag + data
            return c + struct.pack(">I", zlib.crc32(tag + data) & 0xFFFFFFFF)
        ihdr = struct.pack(">IIBBBBB", W, H, 8, 2, 0, 0, 0)
        return (b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", ihdr)
                + chunk(b"IDAT", zlib.compress(bytes(raw), 9))
                + chunk(b"IEND", b""))


def draw():
    c = Canvas()
    # night wall, soft vertical gradient
    c.fill(NIGHT)
    for i in range(24):
        t = i / 23
        col = tuple(int(NIGHT[k] + (NIGHT2[k] - NIGHT[k]) * t) for k in range(3))
        c.rect(0, i * H / 24, W, H / 24 + 1, col)
    # small window + crescent moon, top left
    c.rect(52, 48, 208, 244, INK)
    c.rect(66, 62, 180, 216, (22, 30, 66))
    c.circle(182, 128, 38, MOON)
    c.circle(162, 118, 34, (22, 30, 66))
    for sx, sy in [(96, 96), (118, 176), (92, 238), (216, 216)]:
        c.circle(sx, sy, 5, WHITE)
    c.rect(150, 62, 10, 216, INK)
    c.rect(66, 164, 180, 10, INK)
    # floor rug + mattress
    c.ellipse(512, 1024, 660, 220, RUG)
    c.ellipse(512, 1012, 560, 176, RUG2)
    c.ellipse(560, 896, 470, 118, INK)
    c.ellipse(560, 888, 458, 108, BED)
    c.ellipse(560, 876, 418, 88, (250, 246, 236))

    # ============ THE CAT: an immovable orange boulder, right side ============
    # tail curled up behind, tip twitching in a dream
    c.arc(930, 620, 86, 210, -0.5, 2.2, 78, INK)
    c.arc(930, 620, 86, 210, -0.5, 2.2, 58, CAT)
    c.arc(930, 620, 86, 210, 1.75, 2.2, 58, CAT_D)
    # huge body loaf
    c.ellipse(700, 672, 352, 252, INK, rot=-0.04)
    c.ellipse(700, 664, 340, 240, CAT, rot=-0.04)
    # cream belly, rising and falling (drawn mid-snore, big and round)
    c.ellipse(712, 736, 248, 152, CREAM, rot=-0.04)
    # back stripes
    for sx, sy, rot in [(520, 486, 0.45), (636, 452, 0.18), (758, 446, -0.1)]:
        c.ellipse(sx, sy, 25, 60, CAT_D, rot=rot)
    # hind paw sticking out at bottom right, toes curled
    c.ellipse(872, 864, 104, 54, INK, rot=-0.15)
    c.ellipse(872, 858, 94, 45, CAT_L, rot=-0.15)
    for tx in (-44, 0, 44):
        c.line(872 + tx, 878, 872 + tx, 898, 7, INK)
    # head, enormous, sunk into the body
    c.circle(724, 402, 202, INK)
    c.circle(724, 394, 190, CAT)
    # ears: left one flopped flat over the side of the head (soundproofing)
    c.polygon([(566, 300), (452, 356), (540, 452)], INK)
    c.polygon([(566, 314), (478, 356), (542, 430)], CAT)
    c.polygon([(556, 330), (500, 358), (540, 408)], PINK)
    # right ear upright but with a pink earplug in it
    c.polygon([(806, 244), (916, 128), (940, 316)], INK)
    c.polygon([(820, 244), (904, 158), (922, 298)], CAT)
    c.polygon([(838, 246), (894, 186), (906, 282)], PINK)
    c.arc(884, 300, 34, 64, -0.4, 1.5, 7, (240, 90, 130))
    c.circle(866, 278, 25, INK)
    c.circle(866, 278, 18, (240, 90, 130))
    c.circle(859, 271, 6, WHITE)
    # forehead stripes
    for sx in (662, 724, 786):
        c.ellipse(sx, 262, 17, 48, CAT_D)
    # muzzle
    c.ellipse(724, 492, 122, 84, CREAM)
    # eyes squeezed blissfully shut, deep-sleep curves
    c.arc(626, 408, 54, 36, math.pi * 0.05, math.pi * 0.95, 16, INK)
    c.arc(824, 408, 54, 36, math.pi * 0.05, math.pi * 0.95, 16, INK)
    # nose + tiny snoring mouth, tongue tip out
    c.polygon([(698, 466), (750, 466), (724, 494)], INK)
    c.polygon([(704, 470), (744, 470), (724, 490)], PINK)
    c.arc(698, 500, 28, 20, 0.1, math.pi * 0.9, 9, INK)
    c.arc(752, 500, 28, 20, 0.1, math.pi * 0.9, 9, INK)
    c.ellipse(724, 528, 17, 12, PINK)
    # drooping whiskers
    for dy, bend in [(-14, 30), (10, 46), (34, 60)]:
        c.line(622, 482 + dy, 486, 496 + dy + bend, 7, WHITE)
        c.line(828, 482 + dy, 968, 496 + dy + bend, 7, WHITE)
    # blush + drool bubble
    c.ellipse(580, 484, 40, 22, (250, 160, 130))
    c.ellipse(870, 484, 40, 22, (250, 160, 130))
    c.circle(792, 540, 27, (170, 220, 250))
    c.circle(782, 530, 8, WHITE)
    # sleep bubbles drifting up (no letters, ever)
    for bx, by, br in [(898, 196, 18), (940, 128, 28), (972, 52, 38)]:
        c.circle(bx, by, br, INK)
        c.circle(bx, by, br - 6, (196, 226, 252))
        c.circle(bx - br // 3, by - br // 3, max(4, br // 4), WHITE)

    # ============ THE CLOCK: throwing its whole body at the problem ============
    # shake lines: ghost outlines either side of the body
    for dx in (-34, 34):
        c.arc(268 + dx, 646, 168, 190, math.pi * 0.62, math.pi * 1.38, 10, (150, 170, 230))
    # braced legs, feet sliding backwards, skid marks
    c.line(196, 812, 96, 916, 30, INK)
    c.line(196, 812, 96, 916, 18, GREY)
    c.ellipse(88, 926, 52, 22, INK)
    c.ellipse(88, 922, 44, 16, RED_D)
    c.line(330, 822, 300, 932, 30, INK)
    c.line(330, 822, 300, 932, 18, GREY)
    c.ellipse(300, 942, 52, 22, INK)
    c.ellipse(300, 938, 44, 16, RED_D)
    for sx in (150, 196, 242):
        c.line(sx, 952, sx + 34, 952, 8, (70, 52, 84))
    # bells, ringing hard, with motion arcs
    c.line(168, 500, 210, 548, 20, INK)
    c.line(384, 500, 344, 548, 20, INK)
    c.ellipse(140, 468, 78, 52, INK, rot=-0.65)
    c.ellipse(142, 465, 67, 42, GOLD, rot=-0.65)
    c.ellipse(414, 468, 78, 52, INK, rot=0.65)
    c.ellipse(412, 465, 67, 42, GOLD, rot=0.65)
    c.ellipse(122, 452, 30, 15, (255, 224, 140), rot=-0.65)
    for r in (104, 140):
        c.arc(140, 468, r, r * 0.82, math.pi * 0.92, math.pi * 1.58, 11, GOLD)
        c.arc(414, 468, r, r * 0.82, math.pi * 1.42, math.pi * 2.08, 11, GOLD)
    # hammer blurred between the bells
    c.line(277, 516, 238, 452, 13, INK)
    c.circle(234, 446, 19, INK); c.circle(234, 446, 12, GOLD)
    c.line(277, 516, 318, 452, 13, INK)
    c.circle(322, 446, 19, INK); c.circle(322, 446, 12, GOLD)
    # body: leaning hard toward the cat, face flushed with effort
    c.ellipse(277, 656, 186, 202, INK, rot=0.10)
    c.ellipse(277, 650, 174, 190, RED, rot=0.10)
    c.ellipse(280, 652, 146, 162, INK, rot=0.10)
    c.ellipse(280, 652, 136, 152, FACE, rot=0.10)
    c.ellipse(280, 700, 118, 104, (255, 226, 196), rot=0.10)  # flushed lower face
    # tick marks around the dial (no numerals: no text)
    for k in range(12):
        a = k * math.pi / 6 + 0.10
        x1 = 280 + 112 * math.cos(a); y1 = 652 + 128 * math.sin(a)
        x2 = 280 + 128 * math.cos(a); y2 = 652 + 144 * math.sin(a)
        c.line(x1, y1, x2, y2, 9 if k % 3 == 0 else 5, INK)
    # clock hands on the forehead, both pointing straight up: it IS time
    c.line(280, 596, 280, 540, 12, INK)
    c.line(280, 596, 322, 562, 10, RED_D)
    c.circle(280, 596, 13, INK)
    # eyes squeezed shut with effort (> <), brows angled down
    c.line(176, 622, 222, 644, 15, INK)
    c.line(222, 644, 176, 668, 15, INK)
    c.line(384, 622, 338, 644, 15, INK)
    c.line(338, 644, 384, 668, 15, INK)
    # huge screaming mouth
    c.ellipse(280, 742, 58, 52, INK)
    c.ellipse(280, 746, 47, 42, (140, 40, 60))
    c.ellipse(280, 772, 30, 17, PINK)
    c.rect(246, 700, 30, 22, WHITE)  # two front teeth
    c.rect(284, 700, 30, 22, WHITE)
    # puffed red cheeks
    c.ellipse(178, 724, 34, 26, (244, 130, 120))
    c.ellipse(384, 724, 34, 26, (244, 130, 120))
    # sweat drops flying off
    for sx, sy, rot in [(72, 586, -0.8), (52, 692, -1.2), (66, 486, -0.5), (478, 556, 0.8)]:
        c.ellipse(sx, sy, 15, 26, INK, rot=rot)
        c.ellipse(sx, sy, 10, 20, (140, 205, 250), rot=rot)
    # both arms shoving against the cat's cheek/body, elbows locked
    c.line(420, 700, 548, 640, 34, INK)
    c.line(420, 700, 548, 640, 21, RED)
    c.line(428, 772, 556, 742, 34, INK)
    c.line(428, 772, 556, 742, 21, RED)
    # white-gloved hands flattened on the cat, fur denting around them
    for hx, hy in [(562, 636), (570, 740)]:
        c.ellipse(hx, hy, 40, 48, CAT_D)      # dent shadow in the fur
        c.circle(hx, hy, 34, INK)
        c.circle(hx, hy, 27, WHITE)
        for fx in (-16, 0, 16):
            c.line(hx + fx, hy - 22, hx + fx + 6, hy - 40, 11, INK)
            c.line(hx + fx, hy - 22, hx + fx + 6, hy - 40, 6, WHITE)
    # strain stars where the hands press
    for cx0, cy0 in [(612, 596), (622, 788)]:
        for k in range(4):
            a = k * math.pi / 2 + 0.4
            c.line(cx0 + 10 * math.cos(a), cy0 + 10 * math.sin(a),
                   cx0 + 30 * math.cos(a), cy0 + 30 * math.sin(a), 8, GOLD)

    # ============ punchline: the cat's paw, asleep, holds the clock off ============
    c.line(628, 618, 478, 462, 96, INK)
    c.line(628, 618, 478, 462, 78, CAT)
    for sx, sy in [(548, 528), (592, 572)]:
        c.ellipse(sx, sy, 15, 32, CAT_D, rot=0.85)
    # paw pressed flat over the clock's right bell, muting it;
    # the gold bell still peeks out from under the paw's lower edge
    c.ellipse(414, 492, 62, 34, INK, rot=0.65)
    c.ellipse(414, 490, 53, 26, GOLD, rot=0.65)
    c.ellipse(458, 438, 84, 60, INK, rot=0.35)
    c.ellipse(458, 432, 74, 51, CAT_L, rot=0.35)
    for tx in (-40, 0, 40):
        c.line(458 + tx, 458, 458 + tx - 6, 480, 8, INK)
    # pink toe beans peeking at the paw's edge
    c.ellipse(398, 466, 17, 13, PINK)
    c.ellipse(430, 482, 15, 11, PINK)
    return c


def main():
    out_dir = (os.environ.get("OUTPUT_DIR")
               or os.environ.get("MAKEFUN_OUTPUT_DIR") or "/output")
    os.makedirs(out_dir, exist_ok=True)
    data = draw().downsample_png()
    with open(os.path.join(out_dir, "entry.png"), "wb") as f:
        f.write(data)


if __name__ == "__main__":
    main()
