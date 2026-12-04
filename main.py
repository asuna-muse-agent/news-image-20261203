#!/usr/bin/env python3
"""news-image-20261203: Thursday 3 December 2026 front page.

Pure-stdlib renderer (struct/zlib only). Draws a 1024x1024 newspaper front
page: dark navy masthead, 6-stat strip, 3 drawn-scene heroes, 11 mini-scene
secondaries, 16 briefs, one dotted world map, DATE CHECK box, footer.
Deterministic: no randomness, no time, no I/O besides the PNG write.
"""
import math
import os
import struct
import zlib

W, H = 1024, 1024

# ---------------------------------------------------------------- palette
CREAM = (247, 242, 231)
PAPER = (252, 249, 240)
INK = (20, 30, 48)
NAVY = (13, 34, 64)
NAVY2 = (19, 54, 96)
NAVY3 = (28, 72, 120)
RED = (178, 32, 44)
RED_DK = (140, 22, 32)
GOLD = (201, 162, 39)
GOLD_LT = (232, 196, 90)
TEAL = (16, 110, 100)
GREEN = (34, 118, 58)
GREEN_DK = (24, 88, 44)
ORANGE = (216, 108, 28)
ORANGE_LT = (240, 150, 60)
GREY = (96, 100, 110)
GREY_LT = (200, 196, 184)
SLATE = (122, 138, 158)
SLATE_DK = (84, 98, 120)
WHITE = (255, 255, 255)
BLACK = (10, 12, 18)
SKY_DK = (16, 32, 64)
SKY_MD = (38, 68, 110)
SKY_LT = (120, 150, 190)
SEA = (24, 80, 110)
SEA_DK = (16, 56, 84)
SAND = (214, 190, 150)
BROWN = (110, 74, 44)
BROWN_DK = (74, 48, 28)
YELLOW = (244, 200, 60)

BUF = bytearray(W * H * 3)
for _i in range(0, W * H * 3, 3):
    BUF[_i] = CREAM[0]
    BUF[_i + 1] = CREAM[1]
    BUF[_i + 2] = CREAM[2]


def set_px(x, y, c):
    if 0 <= x < W and 0 <= y < H:
        o = (y * W + x) * 3
        BUF[o] = c[0]
        BUF[o + 1] = c[1]
        BUF[o + 2] = c[2]


def rect(x, y, w, h, c):
    x0 = max(0, int(x))
    y0 = max(0, int(y))
    x1 = min(W, int(x + w))
    y1 = min(H, int(y + h))
    if x1 <= x0 or y1 <= y0:
        return
    row = bytes(c) * (x1 - x0)
    for yy in range(y0, y1):
        o = (yy * W + x0) * 3
        BUF[o:o + len(row)] = row


def hline(x, y, w, c):
    rect(x, y, w, 1, c)


def vline(x, y, h, c):
    rect(x, y, 1, h, c)


def line(x0, y0, x1, y1, c, wd=1):
    dx = x1 - x0
    dy = y1 - y0
    n = max(abs(dx), abs(dy), 1)
    r = wd // 2
    for i in range(n + 1):
        x = x0 + dx * i // n
        y = y0 + dy * i // n
        rect(x - r, y - r, wd, wd, c)


def circle(cx, cy, r, c):
    r = int(r)
    for dy in range(-r, r + 1):
        dx = int(math.sqrt(max(0, r * r - dy * dy)))
        hline(cx - dx, cy + dy, 2 * dx + 1, c)


def ring(cx, cy, r, c, wd=1):
    for k in range(wd):
        rr = r - k
        if rr <= 0:
            break
        for a in range(360):
            t = math.radians(a)
            set_px(int(cx + rr * math.cos(t)), int(cy + rr * math.sin(t)), c)


def ellipse(cx, cy, rx, ry, c):
    rx = int(rx)
    ry = int(ry)
    for dy in range(-ry, ry + 1):
        t = dy / float(ry) if ry else 0.0
        dx = int(rx * math.sqrt(max(0.0, 1.0 - t * t)))
        hline(cx - dx, cy + dy, 2 * dx + 1, c)


def poly(pts, c):
    if len(pts) < 3:
        return
    ys = [p[1] for p in pts]
    for y in range(max(0, min(ys)), min(H, max(ys) + 1)):
        xs = []
        n = len(pts)
        for i in range(n):
            x0, y0 = pts[i]
            x1, y1 = pts[(i + 1) % n]
            if (y0 <= y < y1) or (y1 <= y < y0):
                t = (y - y0) / float(y1 - y0)
                xs.append(x0 + t * (x1 - x0))
        if len(xs) >= 2:
            xs.sort()
            hline(int(xs[0]), y, int(xs[-1]) - int(xs[0]) + 1, c)


# ------------------------------------------------------------------- font
# 5x7 bitmap font, row-major strings of 0/1. Uppercase only; text is
# uppercased before drawing.
_FONT_RAW = """
A 01110 10001 10001 11111 10001 10001 10001
B 11110 10001 10001 11110 10001 10001 11110
C 01110 10001 10000 10000 10000 10001 01110
D 11110 10001 10001 10001 10001 10001 11110
E 11111 10000 10000 11110 10000 10000 11111
F 11111 10000 10000 11110 10000 10000 10000
G 01110 10001 10000 10111 10001 10001 01111
H 10001 10001 10001 11111 10001 10001 10001
I 01110 00100 00100 00100 00100 00100 01110
J 00111 00010 00010 00010 00010 10010 01100
K 10001 10010 10100 11000 10100 10010 10001
L 10000 10000 10000 10000 10000 10000 11111
M 10001 11011 10101 10101 10001 10001 10001
N 10001 11001 10101 10011 10001 10001 10001
O 01110 10001 10001 10001 10001 10001 01110
P 11110 10001 10001 11110 10000 10000 10000
Q 01110 10001 10001 10001 10101 10010 01101
R 11110 10001 10001 11110 10100 10010 10001
S 01111 10000 10000 01110 00001 00001 11110
T 11111 00100 00100 00100 00100 00100 00100
U 10001 10001 10001 10001 10001 10001 01110
V 10001 10001 10001 10001 10001 01010 00100
W 10001 10001 10001 10101 10101 10101 01010
X 10001 10001 01010 00100 01010 10001 10001
Y 10001 10001 01010 00100 00100 00100 00100
Z 11111 00001 00010 00100 01000 10000 11111
0 01110 10001 10011 10101 11001 10001 01110
1 00100 01100 00100 00100 00100 00100 01110
2 01110 10001 00001 00110 01000 10000 11111
3 11111 00010 00100 00010 00001 10001 01110
4 00010 00110 01010 10010 11111 00010 00010
5 11111 10000 11110 00001 00001 10001 01110
6 00110 01000 10000 11110 10001 10001 01110
7 11111 00001 00010 00100 01000 01000 01000
8 01110 10001 10001 01110 10001 10001 01110
9 01110 10001 10001 01111 00001 00010 01100
  00000 00000 00000 00000 00000 00000 00000
. 00000 00000 00000 00000 00000 01100 01100
, 00000 00000 00000 00000 01100 00100 01000
: 00000 01100 01100 00000 01100 01100 00000
; 00000 01100 01100 00000 01100 00100 01000
! 00100 00100 00100 00100 00100 00000 00100
? 01110 10001 00001 00010 00100 00000 00100
' 00100 00100 01000 00000 00000 00000 00000
" 01010 01010 01010 00000 00000 00000 00000
- 00000 00000 00000 01110 00000 00000 00000
/ 00001 00010 00010 00100 01000 01000 10000
( 00010 00100 01000 01000 01000 00100 00010
) 01000 00100 00010 00010 00010 00100 01000
% 11001 11010 00010 00100 01000 01011 10011
° 01100 10010 10010 01100 00000 00000 00000
+ 00000 00100 00100 01110 00100 00100 00000
& 01100 10010 10100 01000 10101 10010 01101
= 00000 00000 11111 00000 11111 00000 00000
$ 00100 01111 10100 01110 00101 11110 00100
# 01010 01010 11111 01010 11111 01010 01010
* 00000 10101 01110 11111 01110 10101 00000
< 00010 00100 01000 10000 01000 00100 00010
> 01000 00100 00010 00001 00010 00100 01000
[ 01110 01000 01000 01000 01000 01000 01110
] 01110 00010 00010 00010 00010 00010 01110
_ 00000 00000 00000 00000 00000 00000 11111
· 00000 00000 01100 01100 00000 00000 00000
× 00000 10001 01010 00100 01010 10001 00000
"""
FONT = {}
for _ln in _FONT_RAW.strip().split("\n"):
    _parts = _ln.split(" ")
    _ch = _parts[0]
    if _ch == "":
        _ch = " "
    FONT[_ch] = _parts[1:8]

# Pre-render each glyph at scale 1 as a list of (dx, dy) pixels.
_GLYPH_PX = {}
for _ch, _rows in FONT.items():
    _px = []
    for _ry, _row in enumerate(_rows):
        for _rx, _bit in enumerate(_row):
            if _bit == "1":
                _px.append((_rx, _ry))
    _GLYPH_PX[_ch] = _px


def _norm(s):
    return (s.replace("’", "'").replace("‘", "'").replace("—", "-")
             .replace("–", "-").replace("“", '"').replace("”", '"'))


def text_w(s, scale):
    s = _norm(s).upper()
    return len(s) * 6 * scale - scale


def draw_text(x, y, s, scale, c):
    s = _norm(s).upper()
    cx = int(x)
    for ch in s:
        pxs = _GLYPH_PX.get(ch)
        if pxs is None:
            pxs = _GLYPH_PX.get("?", [])
        for dx, dy in pxs:
            rect(cx + dx * scale, y + dy * scale, scale, scale, c)
        cx += 6 * scale
    return cx


def draw_text_c(x, y, s, scale, c):
    """Centred on x."""
    return draw_text(x - text_w(s, scale) // 2, y, s, scale, c)


def draw_text_r(x, y, s, scale, c):
    """Right-aligned at x."""
    return draw_text(x - text_w(s, scale), y, s, scale, c)


def wrap(s, maxw, scale):
    words = _norm(s).upper().split(" ")
    lines = []
    cur = ""
    for wd in words:
        trial = (cur + " " + wd).strip()
        if text_w(trial, scale) <= maxw or not cur:
            cur = trial
        else:
            lines.append(cur)
            cur = wd
    if cur:
        lines.append(cur)
    return lines


def draw_wrapped(x, y, s, scale, c, maxw, lh=None, max_lines=None):
    if lh is None:
        lh = 7 * scale + 2
    lines = wrap(s, maxw, scale)
    if max_lines is not None:
        lines = lines[:max_lines]
    for i, ln in enumerate(lines):
        draw_text(x, y + i * lh, ln, scale, c)
    return y + len(lines) * lh

# ---------------------------------------------------------------- world map
# Dotted world map: 16 rows x 80 cols. Each row lists (x0, x1) land spans.
# Longitude -170..+190 maps to cols 0..80; latitude 72..-56 to rows 0..16.
MAP_ROWS = [
    [(3, 22), (31, 33), (44, 76)],
    [(2, 23), (31, 33), (43, 77)],
    [(3, 23), (38, 40), (42, 47), (49, 77)],
    [(4, 24), (38, 47), (49, 76)],
    [(5, 24), (38, 47), (50, 75), (76, 77)],
    [(6, 24), (38, 47), (50, 73)],
    [(7, 16), (20, 24), (38, 48), (50, 52), (54, 58), (60, 66)],
    [(9, 15), (38, 47), (53, 57), (60, 66)],
    [(14, 21), (39, 46), (61, 66)],
    [(15, 22), (40, 46), (62, 70)],
    [(16, 22), (40, 45), (63, 70)],
    [(16, 22), (40, 44), (65, 73)],
    [(17, 21), (40, 44), (65, 74)],
    [(18, 20), (41, 43), (66, 73), (76, 77)],
    [(18, 19), (41, 42), (67, 72)],
    [(18, 19), (76, 77)],
]

# (number, name, lon, lat)
PINS = [
    (1, "KYIV", 30.5, 50.5),
    (2, "TIANJIN", 117.2, 39.1),
    (3, "NOUADHIBOU", -16.0, 20.9),
    (4, "KATHMANDU", 85.3, 27.7),
    (5, "COLOMBO", 79.9, 6.9),
    (6, "GAZA", 34.5, 31.5),
    (7, "SEOUL", 127.0, 37.5),
    (8, "NEW YORK", -74.0, 40.7),
    (9, "RIYADH", 46.7, 24.6),
    (10, "TOKYO", 139.7, 35.7),
    (11, "KHARTOUM", 32.5, 15.6),
    (12, "CAPE TOWN", 18.4, -33.9),
]


def draw_map(mx, my, mw, mh):
    rect(mx, my, mw, mh, PAPER)
    rect(mx, my, mw, 1, INK)
    px = mw / 80.0
    py = mh / 16.0
    for r, spans in enumerate(MAP_ROWS):
        cy = my + int((r + 0.5) * py)
        for x0, x1 in spans:
            for gx in range(x0, x1 + 1):
                cx = mx + int((gx + 0.5) * px)
                rect(cx - 2, cy - 2, 4, 4, SLATE)
    for num, _name, lon, lat in PINS:
        gx = (lon + 170.0) / 4.5
        gy = (72.0 - lat) / 8.0
        cx = mx + int(gx * px)
        cy = my + int(gy * py)
        circle(cx, cy, 8, RED)
        ring(cx, cy, 8, WHITE, 1)
        draw_text_c(cx, cy - 3, str(num), 1, WHITE)


# ------------------------------------------------------------- hero scenes
def scene_kyiv(x, y, w, h):
    """Night Kyiv: skyline, searchlights, fire glow over a mall."""
    rect(x, y, w, h, SKY_DK)
    rect(x, y, w, h // 3, (10, 20, 44))
    # stars
    for sx, sy in [(18, 12), (60, 8), (110, 16), (170, 10), (230, 14),
                   (280, 8), (40, 26), (150, 24), (200, 28), (300, 20)]:
        set_px(x + sx, y + sy, WHITE)
        set_px(x + sx + 1, y + sy, WHITE)
    # searchlight beams
    poly([(x + 70, y + h), (x + 96, y + h), (x + 150, y + 18)], (90, 120, 160))
    poly([(x + 250, y + h), (x + 272, y + h), (x + 210, y + 22)], (90, 120, 160))
    # skyline
    base = y + h
    for bx, bw, bh in [(0, 34, 62), (36, 26, 84), (64, 40, 58), (106, 30, 92),
                       (138, 34, 66), (174, 28, 80), (204, 36, 60),
                       (242, 30, 86), (274, 34, 64), (308, 17, 74)]:
        rect(x + bx, base - bh, bw, bh, (8, 16, 34))
        for wy in range(base - bh + 8, base - 6, 12):
            for wx in range(x + bx + 5, x + bx + bw - 4, 10):
                if (wx + wy) % 3 == 0:
                    rect(wx, wy, 3, 4, YELLOW)
    # damaged opera house facade, centre-left
    rect(x + 118, base - 46, 54, 46, (52, 58, 74))
    for cx in range(x + 124, x + 168, 11):
        rect(cx, base - 40, 5, 26, (20, 26, 44))
    # fire glow + smoke over the mall, right
    ellipse(x + 258, base - 14, 44, 14, ORANGE)
    ellipse(x + 258, base - 18, 28, 9, (240, 170, 40))
    for sx, sy, sr in [(240, 62, 12), (258, 48, 16), (278, 60, 11),
                       (250, 34, 9)]:
        circle(x + sx, y + sy, sr, (110, 112, 118))
    # mall block
    rect(x + 222, base - 34, 76, 34, (30, 34, 48))
    rect(x + 222, base - 38, 76, 4, RED_DK)
    # street + rescue figures
    rect(x, base - 8, w, 8, (14, 18, 30))
    for fx in (40, 90, 150):
        circle(x + fx, base - 18, 4, (230, 230, 225))
        rect(x + fx - 3, base - 14, 6, 12, ORANGE)
    rect(x + 96, base - 16, 44, 4, (220, 220, 210))  # stretcher


def scene_tianjin(x, y, w, h):
    """Tianjin port at dusk: bridge, private train, cranes, flags."""
    # dusk sky bands
    for i, c in enumerate([(94, 52, 74), (150, 84, 70), (214, 130, 70),
                           (240, 178, 96)]):
        rect(x, y + i * (h // 5), w, h // 5 + 1, c)
    circle(x + 268, y + 26, 16, (250, 220, 140))
    # sea
    rect(x, y + h * 3 // 5, w, h * 2 // 5, SEA_DK)
    for wy in range(y + h * 3 // 5 + 8, y + h - 4, 12):
        for wx in range(x + 8, x + w - 8, 26):
            line(wx, wy, wx + 12, wy, (70, 130, 170), 1)
    # port cranes
    for cx in (36, 292):
        rect(x + cx, y + 26, 4, h * 3 // 5 - 26, (40, 44, 58))
        line(x + cx, y + 26, x + cx + 44, y + 40, (40, 44, 58), 3)
        line(x + cx + 44, y + 40, x + cx + 44, y + 52, (40, 44, 58), 2)
        rect(x + cx + 38, y + 52, 12, 8, (200, 60, 50))
    # bridge + train
    by = y + h * 2 // 5
    rect(x, by, w, 8, (52, 52, 62))
    for px in range(x + 12, x + w - 8, 34):
        rect(px, by + 8, 6, h * 3 // 5 - 8, (52, 52, 62))
    rect(x + 60, by - 26, 205, 26, (24, 90, 60))  # train, green
    rect(x + 60, by - 26, 205, 5, (16, 64, 44))
    for wx in range(x + 68, x + 258, 16):
        rect(wx, by - 20, 9, 10, (250, 220, 120))
    rect(x + 60, by - 30, 10, 4, GOLD)  # loco light
    # flags on the quay
    for fx, fc in [(x + 18, RED), (x + 296, (30, 60, 160))]:
        rect(fx, y + h - 46, 2, 46, (220, 220, 210))
        rect(fx + 2, y + h - 46, 18, 11, fc)
    # docked ship silhouette
    rect(x + 120, y + h - 26, 90, 16, (20, 26, 40))
    rect(x + 150, y + h - 38, 26, 12, (20, 26, 40))


def scene_boat(x, y, w, h):
    """Overloaded pirogue at dawn, rescue boat alongside."""
    for i, c in enumerate([(250, 214, 160), (240, 178, 130), (214, 150, 120),
                           (190, 140, 130)]):
        rect(x, y + i * (h // 6), w, h // 6 + 1, c)
    circle(x + 52, y + 24, 14, (252, 226, 120))
    rect(x, y + h * 3 // 5, w, h * 2 // 5, SEA)
    for wy in range(y + h * 3 // 5 + 10, y + h - 4, 12):
        for wx in range(x + 6, x + w - 6, 30):
            line(wx, wy, wx + 14, wy, (120, 180, 200), 1)
    # pirogue hull
    hy = y + h * 3 // 5 + 6
    poly([(x + 28, hy), (x + 290, hy), (x + 268, hy + 30),
          (x + 52, hy + 30)], (96, 58, 30))
    rect(x + 28, hy, 262, 4, (70, 42, 20))
    # crowded figures
    for i, fx in enumerate(range(x + 44, x + 282, 13)):
        circle(fx, hy - 8, 4, (40, 28, 20))
        rect(fx - 4, hy - 4, 8, 8, ORANGE if i % 3 == 0 else (30, 90, 130))
    # life rings
    for rx in (x + 70, x + 240):
        ring(rx, hy + 16, 8, WHITE, 2)
        ring(rx, hy + 16, 8, ORANGE, 1)
    # rescue boat alongside, right
    poly([(x + 296, hy + 2), (x + 322, hy + 2), (x + 314, hy + 18),
          (x + 300, hy + 18)], (230, 230, 225))
    rect(x + 296, hy - 8, 26, 10, ORANGE)
    rect(x + 302, hy - 8, 4, 10, WHITE)


# ------------------------------------------------------- secondary scenes
def _mini_bg(x, y, w, h, c):
    rect(x, y, w, h, c)
    rect(x, y, w, h, INK) if False else None
    rect(x, y, w, 1, INK)
    rect(x, y + h - 1, w, 1, INK)
    rect(x, y, 1, h, INK)
    rect(x + w - 1, y, 1, h, INK)


def scene_chart(x, y, w, h):
    _mini_bg(x, y, w, h, (238, 240, 244))
    # dashed 2C line
    for dx in range(0, w - 4, 10):
        rect(x + 4 + dx, y + 16, 6, 2, RED)
    draw_text(x + w - 30, y + 4, "2C", 1, RED)
    # axes
    line(x + 6, y + h - 8, x + w - 4, y + h - 8, INK, 1)
    line(x + 6, y + 4, x + 6, y + h - 8, INK, 1)
    # daily anomaly line, peak 28 Nov
    pts = [(x + 8, y + 34), (x + 30, y + 30), (x + 55, y + 28),
           (x + 80, y + 26), (x + 105, y + 22), (x + 128, y + 12),
           (x + 148, y + 20)]
    for a, b in zip(pts, pts[1:]):
        line(a[0], a[1], b[0], b[1], NAVY2, 2)
    circle(pts[5][0], pts[5][1], 4, RED)
    draw_text(x + 112, y + 2, "2.30", 1, RED)


def scene_gavel(x, y, w, h):
    _mini_bg(x, y, w, h, (240, 232, 214))
    rect(x + 30, y + h - 14, w - 60, 6, BROWN_DK)  # bench
    # gavel: head top-left, handle diagonal down-right
    rect(x + 16, y + 8, 32, 13, BROWN)
    rect(x + 16, y + 8, 32, 3, BROWN_DK)
    rect(x + 16, y + 18, 32, 3, BROWN_DK)
    line(x + 40, y + 21, x + 82, y + 38, BROWN_DK, 4)
    # golden turtle figurine, bottom-right
    ellipse(x + 118, y + 32, 14, 9, GOLD)
    circle(x + 132, y + 30, 4, GOLD)
    circle(x + 132, y + 30, 1, INK)
    for lx in (x + 106, x + 118, x + 128):
        rect(lx, y + 39, 3, 4, GOLD)


def scene_clipper(x, y, w, h):
    _mini_bg(x, y, w, h, (12, 20, 40))
    circle(x + 44, y + 26, 20, (52, 110, 180))  # earth
    ellipse(x + 36, y + 20, 10, 6, GREEN)
    ellipse(x + 50, y + 32, 8, 5, GREEN)
    circle(x + 128, y + 14, 7, (214, 178, 120))  # jupiter
    # spacecraft
    rect(x + 84, y + 22, 16, 10, (200, 200, 205))
    rect(x + 72, y + 25, 12, 4, (140, 150, 170))
    rect(x + 100, y + 25, 12, 4, (140, 150, 170))
    line(x + 84, y + 20, x + 92, y + 12, (220, 220, 220), 2)
    for sx, sy in [(20, 8), (70, 10), (140, 34), (110, 40), (30, 40)]:
        set_px(x + sx, y + sy, WHITE)


def scene_nepal(x, y, w, h):
    _mini_bg(x, y, w, h, (232, 238, 244))
    poly([(x + 4, y + h - 6), (x + 52, y + 8), (x + 96, y + h - 6)],
         (140, 150, 164))
    poly([(x + 60, y + h - 6), (x + 112, y + 2), (x + 156, y + h - 6)],
         (168, 176, 188))
    poly([(x + 44, y + 14), (x + 52, y + 8), (x + 60, y + 14)], WHITE)
    # prayer flags
    line(x + 8, y + 12, x + 150, y + 20, INK, 1)
    for i, fc in enumerate([RED, GOLD, GREEN, (240, 240, 240), (52, 110, 180)]):
        rect(x + 16 + i * 26, y + 14 + i, 12, 8, fc)
    # tents
    poly([(x + 100, y + h - 6), (x + 116, y + h - 22), (x + 132, y + h - 6)],
         ORANGE)
    poly([(x + 126, y + h - 6), (x + 140, y + h - 18), (x + 154, y + h - 6)],
         (240, 240, 235))


def scene_flood(x, y, w, h):
    _mini_bg(x, y, w, h, (200, 214, 224))
    rect(x, y + h // 2, w, h // 2, (40, 100, 150))
    for wy in range(y + h // 2 + 6, y + h - 4, 10):
        for wx in range(x + 6, x + w - 6, 24):
            line(wx, wy, wx + 10, wy, (140, 190, 220), 1)
    # half-submerged house
    rect(x + 16, y + h // 2 - 14, 44, 22, (200, 170, 120))
    poly([(x + 12, y + h // 2 - 14), (x + 38, y + h // 2 - 28),
          (x + 64, y + h // 2 - 14)], RED_DK)
    rect(x + 34, y + h // 2 - 4, 10, 12, BROWN_DK)
    # rescue boat
    poly([(x + 92, y + h - 18), (x + 140, y + h - 18), (x + 132, y + h - 8),
          (x + 100, y + h - 8)], ORANGE)
    circle(x + 112, y + h - 26, 4, INK)
    rect(x + 108, y + h - 22, 8, 8, (240, 240, 235))
    # rain
    for rx in range(x + 8, x + w - 4, 14):
        line(rx, y + 4, rx - 3, y + 14, SLATE_DK, 1)


def scene_gaza(x, y, w, h):
    _mini_bg(x, y, w, h, (216, 216, 208))
    rect(x, y + h // 2 + 4, w, h // 2 - 4, (120, 110, 96))
    for tx in (x + 10, x + 58, x + 106):
        poly([(tx, y + h - 6), (tx + 22, y + h - 30), (tx + 44, y + h - 6)],
             (240, 240, 232))
        line(tx + 22, y + h - 30, tx + 22, y + h - 38, INK, 1)
        rect(tx + 22, y + h - 38, 10, 7, RED)
    # small figure
    circle(x + 76, y + h - 22, 4, INK)
    rect(x + 73, y + h - 18, 6, 12, INK)
    for rx in range(x + 6, x + w - 4, 12):
        line(rx, y + 4, rx - 2, y + 12, SLATE_DK, 1)
        line(rx + 6, y + 16, rx + 4, y + 24, SLATE_DK, 1)


def scene_chip(x, y, w, h):
    _mini_bg(x, y, w, h, (18, 28, 48))
    rect(x + 44, y + 10, 72, 28, (10, 60, 44))
    rect(x + 44, y + 10, 72, 28, GREEN_DK) if False else None
    rect(x + 44, y + 10, 72, 3, GREEN)
    rect(x + 44, y + 35, 72, 3, GREEN)
    for px in range(x + 50, x + 112, 10):
        rect(px, y + 6, 3, 4, GOLD)
        rect(px, y + 38, 3, 4, GOLD)
    for py in range(y + 16, y + 34, 9):
        rect(x + 40, py, 4, 3, GOLD)
        rect(x + 116, py, 4, 3, GOLD)
    draw_text_c(x + 80, y + 18, "AI", 2, WHITE)
    # senate desk arc
    ellipse(x + 80, y + h + 6, 70, 14, BROWN)
    rect(x + 30, y + h - 8, 100, 8, BROWN_DK)


def scene_tanker(x, y, w, h):
    _mini_bg(x, y, w, h, (206, 222, 232))
    rect(x, y + h // 2 + 6, w, h // 2 - 6, (36, 92, 130))
    for wy in range(y + h // 2 + 12, y + h - 4, 9):
        for wx in range(x + 6, x + w - 6, 26):
            line(wx, wy, wx + 12, wy, (130, 190, 215), 1)
    # tanker hull
    rect(x + 14, y + 14, 110, 18, (140, 40, 36))
    rect(x + 14, y + 14, 110, 4, (90, 24, 22))
    rect(x + 104, y + 4, 20, 10, (240, 240, 235))
    rect(x + 110, y + 8, 4, 6, INK)
    # mine
    circle(x + 138, y + 30, 7, INK)
    for a in range(0, 360, 45):
        t = math.radians(a)
        line(x + 138, y + 30, int(x + 138 + 11 * math.cos(t)),
             int(y + 30 + 11 * math.sin(t)), INK, 1)
    # rial banknote
    rect(x + 8, y + h - 14, 52, 10, (34, 118, 58))
    draw_text(x + 12, y + h - 13, "3M", 1, WHITE)


def scene_pope(x, y, w, h):
    _mini_bg(x, y, w, h, (238, 230, 208))
    # St Peter's dome
    ellipse(x + 80, y + h - 10, 52, 34, (150, 130, 100))
    rect(x + 30, y + h - 12, 100, 12, (170, 150, 118))
    rect(x + 76, y + 2, 8, 12, GOLD)
    circle(x + 80, y + 2, 3, GOLD)
    for cx in range(x + 38, x + 122, 14):
        rect(cx, y + h - 26, 5, 14, (120, 100, 76))
    # candle
    rect(x + 132, y + h - 22, 8, 18, (250, 244, 220))
    ellipse(x + 136, y + h - 26, 4, 7, (240, 170, 40))
    # small church
    rect(x + 8, y + h - 18, 22, 14, (120, 100, 76))
    poly([(x + 6, y + h - 18), (x + 19, y + h - 28), (x + 32, y + h - 18)],
         RED_DK)


def scene_court(x, y, w, h):
    _mini_bg(x, y, w, h, (232, 226, 210))
    rect(x, y + h - 16, w, 16, BROWN_DK)  # bench
    rect(x + 8, y + 6, 60, h - 22, BROWN)  # witness stand
    rect(x + 8, y + 6, 60, 4, BROWN_DK)
    circle(x + 38, y + 18, 6, (240, 220, 190))
    rect(x + 32, y + 24, 12, 10, (30, 60, 110))
    # flag
    rect(x + 96, y + 6, 2, h - 22, INK)
    rect(x + 98, y + 6, 26, 14, (40, 80, 160))
    rect(x + 98, y + 6, 26, 5, GOLD)
    # judge seat
    rect(x + 128, y + 12, 24, 20, (90, 20, 24))
    circle(x + 140, y + 10, 5, (240, 220, 190))


def scene_terminal(x, y, w, h):
    _mini_bg(x, y, w, h, (210, 226, 238))
    # terminal facade
    rect(x + 10, y + 16, 120, h - 26, (220, 224, 216))
    rect(x + 10, y + 16, 120, 5, NAVY2)
    for gx in range(x + 18, x + 122, 16):
        rect(gx, y + 26, 10, h - 40, (90, 140, 180))
    rect(x + 10, y + h - 12, 120, 4, INK)
    draw_text(x + 14, y + h - 10, "T6", 1, WHITE)
    # plane tail + fuselage
    poly([(x + 138, y + 8), (x + 150, y + 8), (x + 146, y + 26),
          (x + 138, y + 26)], (30, 90, 140))
    rect(x + 132, y + 24, 24, 6, (240, 240, 235))
    line(x + 132, y + 27, x + 156, y + 27, (30, 90, 140), 2)

# ------------------------------------------------------------------- data
STATS = [
    ("25", "DEAD ACROSS UKRAINE\nFROM WEDNESDAY'S\nSTRIKES"),
    ("224", "FEARED DEAD IN THE\nMAURITANIA BOAT SINKING"),
    ("2.05°C", "NOVEMBER ABOVE\nPRE-INDUSTRIAL — FIRST\nMONTH OVER 2°C"),
    ("181,000", "US JOBLESS CLAIMS —\nLOWEST SINCE MAY 1969"),
    ("355", "DEAD IN SRI LANKA'S\nCYCLONE DITWAH"),
    ("5,366", "NEPAL TOLL AFTER 3,915\nMISSING DECLARED DEAD"),
]

REGIONS_LINE = ("EUROPE 3 · EAST ASIA 3 · SOUTH ASIA 3 · SE ASIA 1 · "
                "MIDDLE EAST 4 · AFRICA 3 · N. AMERICA 8 · S. AMERICA 1 · "
                "GLOBAL 2 · SPACE 1")

LEGEND = [("REPORTED", GREEN), ("CLAIM", RED), ("FORECAST", GOLD),
          ("ONGOING", NAVY2)]

HEROES = [
    dict(num="1", tag="REPORTED", tagc=GREEN, src="BBC · REUTERS",
         scene=scene_kyiv,
         head="KYIV COUNTS 25 DEAD",
         deck="Wednesday's strikes kill 25 across Ukraine; a Thursday "
              "mall strike adds 4 more. 10 dead in Kyiv, 90+ injured; "
              "German embassy damaged, National Opera hit."),
    dict(num="2", tag="REPORTED", tagc=GREEN, src="XINHUA · KCNA",
         scene=scene_tianjin,
         head="KIM HEADS HOME",
         deck="Three-day state visit ends in Tianjin; first by a North "
              "Korean leader since 1982. Kim toured the port and left by "
              "private train; China confirms the visit has ended."),
    dict(num="3", tag="REPORTED", tagc=GREEN, src="BBC · IOM",
         scene=scene_boat,
         head="224 FEARED DEAD OFF MAURITANIA",
         deck="171 survive after a migrant boat runs aground near "
              "Nouadhibou; the toll is disputed — neither government has "
              "published its own count."),
]

SECONDARIES = [
    dict(num="4", tag="FORECAST", tagc=GOLD, src="COPERNICUS / ERA5",
         scene=scene_chart,
         head="NOVEMBER: 2°C MONTH",
         deck="2.05°C above pre-industrial; peak 2.30°C."),
    dict(num="5", tag="REPORTED", tagc=GREEN, src="SUPREME COURT",
         scene=scene_gavel,
         head="NINE YEARS FOR KIM KEON HEE",
         deck="Court upholds 5-year term; total now 9 years."),
    dict(num="6", tag="REPORTED", tagc=GREEN, src="NASA",
         scene=scene_clipper,
         head="CLIPPER SWINGS PAST EARTH",
         deck="3,200 km at 20:14 UTC; Jupiter arrival April 2030."),
    dict(num="7", tag="REPORTED", tagc=GREEN, src="NDRRMA",
         scene=scene_nepal,
         head="NEPAL: 3,915 MISSING DECLARED DEAD",
         deck="Toll now 5,366; 1,370 still missing."),
    dict(num="8", tag="REPORTED", tagc=GREEN, src="OCHA",
         scene=scene_flood,
         head="DITWAH: 355 DEAD, 366 MISSING",
         deck="1.1m in 1,500+ shelters as Ditwah floods island."),
    dict(num="9", tag="REPORTED", tagc=GREEN, src="CIVIL DEFENCE",
         scene=scene_gaza,
         head="STORM FLOODS 20,000 GAZA TENTS",
         deck="4,902 families hit; boy, 5, drowns in a pond."),
    dict(num="10", tag="REPORTED", tagc=GREEN, src="SENATE BANKING CMTE",
         scene=scene_chip,
         head="HUANG: CHIPS ARE SMUGGLED",
         deck="Nvidia chief admits it to the Senate."),
    dict(num="11", tag="CLAIM", tagc=RED, src="IRGC · UNCORROBORATED",
         scene=scene_tanker,
         head="IRAN CLAIMS ANOTHER TANKER MINED",
         deck="Fifth claim in a week; no vessel named."),
    dict(num="12", tag="REPORTED", tagc=GREEN, src="AP",
         scene=scene_pope,
         head="POPE: CHURCH ATTACKS CONDEMNED",
         deck="Taybeh arson denounced at Wednesday audience."),
    dict(num="13", tag="REPORTED", tagc=GREEN, src="ICC",
         scene=scene_court,
         head="RESSA WRAPS UP AT DUTERTE TRIAL",
         deck="\"Best way to govern is through fear and violence.\""),
    dict(num="14", tag="REPORTED", tagc=GREEN, src="PORT AUTHORITY",
         scene=scene_terminal,
         head="JFK'S NEW TERMINAL 6 OPENS",
         deck="$4.2bn, five gates; Terminal 7 closes today."),
]

BRIEFS = [
    ("15", "JOBLESS CLAIMS", "181,000 — lowest since May 1969; down 10,000."),
    ("16", "EL NINO", "WMO: strongest since 1950; Pacific +3.6°C forecast."),
    ("17", "INDIA PARLIAMENT", "Rajya Sabha passes bills 177-65."),
    ("18", "EPSTEIN BILL II", "Senate passes it unanimously; now to Trump."),
    ("19", "SPOTIFY WRAPPED", "Bad Bunny tops a record 5th time, 19.5bn streams."),
    ("20", "PANTONE 2027", "Aqua Splash (14-4812) is Colour of the Year 2027."),
    ("21", "HOUTHI RIYADH", "Missile debris hits office tower; 4 injured."),
    ("22", "JAPAN-CHINA", "Tokyo rejects Beijing claim as \"unacceptable\"."),
    ("23", "SUDAN HUNGER", "UN chief: famine signs \"flashing red\"; 19m acutely hungry."),
    ("24", "UN LEBANON", "UN: reasonable grounds Israel committed war crimes in Lebanon."),
    ("25", "CAPE TOWN", "122 bodies recovered in funeral-fraud probe."),
    ("26", "CALIFORNIA STORM", "Thousand Oaks gets 10.39 in in 2 days; 200+ rescued."),
    ("27", "ALASKA AFTERSHOCK", "M5.7 aftershock recorded Dec 3 (USGS)."),
    ("28", "CHESS", "Sindarov leads Gukesh 4.5-2.5 at halfway; Game 8 today."),
    ("29", "CHILE ATHLETES", "Chile frees 14 French runners; $49,000 fine, 3-year ban."),
    ("30", "NEW JERSEY RAMPAGE", "Gunman kills 3, then an officer; shot dead by police."),
]

DATE_CHECK = [
    "ALASKA M7.4 QUAKE — 29-30 NOV, NOT 3 DEC",
    "MSF CLINIC STRIKE — FRI 27 NOV, NOT 3 DEC",
    "MYANMAR SCHOOL BUS, 24 KILLED — SUN 29 NOV",
    "INDIA-NZ 2ND TEST DRAWN — ENDED 1 DEC",
    "KIM KEON HEE RULED 3 DEC — NOT 19 NOV",
    "NO 2.24°C DAILY RECORD — 28 NOV PEAK WAS 2.30°C",
]

FOOTER = ("EVERY STORY HERE HAPPENED OR WAS FIRST REPORTED ON THURSDAY 3 DECEMBER 2026. "
          "CLAIM = ONE SIDE'S ACCOUNT, NOT INDEPENDENTLY CONFIRMED. SOURCES: BBC, AP, "
          "REUTERS, COPERNICUS/ERA5, NDRRMA, LABOR DEPT, WMO, ICC, KCNA, IOM, UN OHCHR, "
          "UN NEWS, SENATE BANKING CMTE, PORT AUTHORITY, USGS, FIDE, XINHUA. ORIGINAL DRAWINGS.")


# ------------------------------------------------------------------ layout
def chip(x, y, tag, c):
    w = text_w(tag, 1) + 10
    rect(x, y, w, 11, c)
    draw_text(x + 5, y + 2, tag, 1, WHITE)
    return x + w


def num_badge(x, y, num, d=20):
    circle(x + d // 2, y + d // 2, d // 2, RED)
    ring(x + d // 2, y + d // 2, d // 2, WHITE, 1)
    draw_text_c(x + d // 2, y + 6, num, 1, WHITE)


def section_label(x, y, s):
    draw_text(x, y, s, 1, RED)
    hline(x, y + 10, W - 2 * x, RED)
    return y + 14


def draw_masthead():
    rect(0, 0, W, 108, NAVY)
    rect(0, 108, W, 3, GOLD)
    draw_text(16, 12, "THE WORLD IN ONE DAY", 1, GOLD_LT)
    draw_text_r(W - 16, 12, "NO. 338  ·  PRICE: FREE", 1, (200, 210, 225))
    draw_text(16, 26, "THURSDAY 3 DECEMBER 2026", 6, WHITE)
    draw_text(16, 76,
              "A day of counting the dead in Kyiv and off Mauritania, a farewell in "
              "Tianjin, and the first month the planet ran more than two degrees hot.",
              1, (205, 214, 228))
    draw_text(16, 90,
              "30 STORIES  ·  10 REGIONS  ·  KYIV  ·  TIANJIN  ·  NOUADHIBOU  ·  "
              "KATHMANDU  ·  COLOMBO  ·  GAZA  ·  SEOUL  ·  THE HAGUE  ·  NEW YORK",
              1, GOLD_LT)


def draw_stats(y0=111):
    draw_text(16, y0, "THURSDAY IN NUMBERS", 1, RED)
    colw = (W - 32) // 6
    for i, (num, label) in enumerate(STATS):
        cx = 16 + i * colw
        if i:
            vline(cx - 6, y0 + 12, 44, GREY_LT)
        draw_text(cx, y0 + 11, num, 3, INK)
        ly = y0 + 34
        for ln in label.split("\n"):
            draw_text(cx, ly, ln, 1, GREY)
            ly += 8
    hline(16, y0 + 59, W - 32, INK)
    return y0 + 63


def draw_chips(y0):
    draw_text(16, y0, "REGIONS:", 1, RED)
    draw_text(16 + text_w("REGIONS: ", 1), y0, REGIONS_LINE, 1, INK)
    lx = 16
    draw_text(lx, y0 + 10, "CERTAINTY:", 1, RED)
    lx += text_w("CERTAINTY: ", 1)
    items = [("REPORTED", GREEN, "VERIFIED FACT"),
             ("CLAIM", RED, "ONE SIDE'S CLAIM"),
             ("FORECAST", GOLD, "PROJECTION"),
             ("ONGOING", NAVY2, "STILL DEVELOPING")]
    for i, (name, c, meaning) in enumerate(items):
        rect(lx, y0 + 10, 8, 8, c)
        lx += 11
        txt = name + " = " + meaning
        draw_text(lx, y0 + 10, txt, 1, INK)
        lx += text_w(txt, 1)
        if i < 3:
            draw_text(lx, y0 + 10, " · ", 1, GREY)
            lx += text_w(" · ", 1)
    return y0 + 20


def draw_heroes(y0):
    colw = 325
    gap = 8
    for i, hro in enumerate(HEROES):
        x = 16 + i * (colw + gap)
        hro["scene"](x, y0, colw, 132)
        num_badge(x + 4, y0 + 4, hro["num"], 22)
        sw = text_w(hro["src"], 1) + 8
        rect(x + colw - sw - 4, y0 + 4, sw, 11, INK)
        draw_text(x + colw - sw, y0 + 6, hro["src"], 1, WHITE)
        hy = y0 + 138
        hy = draw_wrapped(x, hy, hro["head"], 3, INK, colw, lh=22)
        hy += 2
        hy = draw_wrapped(x, hy, hro["deck"], 1, (60, 64, 74), colw, lh=9)
        chip(x, y0 + 232, hro["tag"], hro["tagc"])
        draw_text(x + text_w(hro["tag"], 1) + 16, y0 + 233, hro["src"], 1, GREY)
    return y0 + 246


def draw_secondaries(y0):
    y0 = section_label(16, y0, "ALSO LEADING  —  11 MORE STORIES")
    rows = [SECONDARIES[:6], SECONDARIES[6:]]
    for ri, row in enumerate(rows):
        n = len(row)
        colw = (W - 32 - (n - 1) * 8) // n
        for i, sec in enumerate(row):
            x = 16 + i * (colw + 8)
            sec["scene"](x, y0, colw, 44)
            num_badge(x + 3, y0 + 3, sec["num"], 16)
            tw = text_w(sec["tag"], 1) + 8
            rect(x + colw - tw - 3, y0 + 3, tw, 11, sec["tagc"])
            draw_text(x + colw - tw + 1, y0 + 5, sec["tag"], 1, WHITE)
            hy = y0 + 48
            hy = draw_wrapped(x, hy, sec["head"], 2, INK, colw, lh=14,
                              max_lines=3)
            draw_wrapped(x, hy + 1, sec["deck"], 1, (60, 64, 74), colw,
                         lh=9, max_lines=3)
        y0 += 110
    return y0

def draw_briefs(y0):
    y0 = section_label(16, y0, "MORE FROM THE DAY  —  16 BRIEFS")
    colw = (W - 32 - 16) // 2
    for i, (num, head, fact) in enumerate(BRIEFS):
        col = i // 8
        row = i % 8
        x = 16 + col * (colw + 16)
        y = y0 + row * 15
        draw_text(x, y + 1, num, 1, RED)
        line = head + " — " + fact
        # truncate at a word boundary to fit the column
        while text_w(line, 1) > colw - 18 and " " in line:
            line = line.rsplit(" ", 1)[0]
        draw_text(x + 15, y + 1, line, 1, INK)
    return y0 + 8 * 15


def draw_map_section(y0):
    y0 = section_label(16, y0, "WHERE IT HAPPENED")
    draw_map(16, y0, W - 32, 96)
    y = y0 + 96
    key = "  ·  ".join("%d %s" % (n, nm) for n, nm, _lo, _la in PINS)
    draw_text(16, y + 3, key, 1, INK)
    return y + 12


def draw_date_check(y0):
    rect(16, y0, W - 32, 46, PAPER)
    rect(16, y0, W - 32, 46, RED) if False else None
    # red border
    rect(16, y0, W - 32, 2, RED)
    rect(16, y0 + 44, W - 32, 2, RED)
    rect(16, y0, 2, 46, RED)
    rect(W - 18, y0, 2, 46, RED)
    draw_text(24, y0 + 5, "DATE CHECK — THESE ARE NOT 3 DECEMBER NEWS",
              1, RED)
    colw = (W - 48) // 2
    for i, item in enumerate(DATE_CHECK):
        col = i // 3
        row = i % 3
        x = 24 + col * colw
        y = y0 + 17 + row * 9
        draw_text(x, y, "× " + item, 1, INK)
    return y0 + 46


def draw_footer(y0):
    hline(16, y0, W - 32, INK)
    draw_wrapped(16, y0 + 4, FOOTER, 1, (60, 64, 74), W - 32, lh=9)
    return y0 + 20


# ---------------------------------------------------------------------- png
def save_png(path):
    raw = bytearray()
    for yy in range(H):
        raw.append(0)
        o = yy * W * 3
        raw += BUF[o:o + W * 3]
    comp = zlib.compress(bytes(raw), 9)

    def chunk(t, data):
        return (struct.pack(">I", len(data)) + t + data +
                struct.pack(">I", zlib.crc32(t + data) & 0xFFFFFFFF))

    png = b"\x89PNG\r\n\x1a\n"
    png += chunk(b"IHDR", struct.pack(">IIBBBBB", W, H, 8, 2, 0, 0, 0))
    png += chunk(b"IDAT", comp)
    png += chunk(b"IEND", b"")
    with open(path, "wb") as f:
        f.write(png)
    return len(png)


def main():
    draw_masthead()
    y = draw_stats(111)
    y = draw_chips(y)
    y = draw_heroes(y + 4)
    y = draw_secondaries(y + 4)
    y = draw_briefs(y + 4)
    y = draw_map_section(y + 4)
    y = draw_date_check(y + 4)
    y = draw_footer(y + 4)
    os.makedirs("/output", exist_ok=True)
    n = save_png("/output/entry.png")
    print("wrote /output/entry.png %d bytes, bottom=%d" % (n, y))


if __name__ == "__main__":
    main()
