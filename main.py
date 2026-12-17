#!/usr/bin/env python3
"""Sofa Fluff Denial: a proud golden retriever, an exploded sofa, no regrets.

Pure-stdlib deterministic raster cartoon. Draws at 2x and box-downsamples
to a 1024x1024 PNG written to $MAKEFUN_OUTPUT_DIR/entry.png (default /output).
"""
import math
import os
import struct
import zlib

SS = 2
W = 1024 * SS
H = 1024 * SS
PIX = bytearray(W * H * 3)

INK = (62, 40, 34)
WALL = (250, 232, 199)
WALL2 = (244, 219, 178)
FLOOR = (190, 122, 76)
FLOOR2 = (172, 104, 62)
RUG = (176, 72, 66)
RUG2 = (240, 205, 150)
SOFA = (36, 104, 118)
SOFA_L = (63, 143, 156)
SOFA_D = (26, 78, 92)
CUSH = (232, 170, 74)
CUSH_D = (199, 132, 48)
GOLD = (233, 165, 77)
GOLD_L = (249, 203, 118)
GOLD_D = (193, 114, 49)
CREAM = (255, 239, 207)
FLUFF = (255, 253, 245)
FLUFF_S = (228, 211, 184)
RED = (196, 58, 52)
PINK = (244, 160, 140)
WHITE = (255, 255, 255)
GREY = (120, 122, 128)


def S(v):
    return int(round(v * SS))


def span(y, x0, x1, color):
    if y < 0 or y >= H:
        return
    x0 = max(0, x0)
    x1 = min(W, x1)
    if x1 <= x0:
        return
    start = (y * W + x0) * 3
    PIX[start:start + (x1 - x0) * 3] = bytes(color) * (x1 - x0)


def rect(x0, y0, x1, y1, color):
    for y in range(S(y0), S(y1)):
        span(y, S(x0), S(x1), color)


def ellipse(cx, cy, rx, ry, color):
    cx, cy, rx, ry = S(cx), S(cy), S(rx), S(ry)
    if rx <= 0 or ry <= 0:
        return
    for y in range(cy - ry, cy + ry + 1):
        t = (y - cy) / ry
        if abs(t) > 1:
            continue
        dx = int(rx * math.sqrt(1 - t * t))
        span(y, cx - dx, cx + dx, color)


def ellipse_o(cx, cy, rx, ry, color, ow=5):
    ellipse(cx, cy, rx + ow, ry + ow, INK)
    ellipse(cx, cy, rx, ry, color)


def rot_ellipse(cx, cy, rx, ry, deg, color):
    a = math.radians(deg)
    ca, sa = math.cos(a), math.sin(a)
    reach = int(math.hypot(rx, ry)) + 2
    for y_ss in range(S(cy - reach), S(cy + reach) + 1):
        yy = y_ss / SS
        run_start = None
        for xx in range(int(cx - reach), int(cx + reach) + 1):
            dx, dy = xx - cx, yy - cy
            u = dx * ca + dy * sa
            v = -dx * sa + dy * ca
            inside = (u / rx) ** 2 + (v / ry) ** 2 <= 1
            if inside and run_start is None:
                run_start = xx
            if not inside and run_start is not None:
                span(y_ss, S(run_start), S(xx), color)
                run_start = None
        if run_start is not None:
            span(y_ss, S(run_start), S(int(cx + reach)), color)


def rot_ellipse_o(cx, cy, rx, ry, deg, color, ow=5):
    rot_ellipse(cx, cy, rx + ow, ry + ow, deg, INK)
    rot_ellipse(cx, cy, rx, ry, deg, color)


def polygon(points, color):
    pts = [(S(x), S(y)) for x, y in points]
    ys = [p[1] for p in pts]
    for y in range(min(ys), max(ys) + 1):
        nodes = []
        n = len(pts)
        for i in range(n):
            x0, y0 = pts[i]
            x1, y1 = pts[(i + 1) % n]
            if y0 == y1:
                continue
            if (y0 <= y < y1) or (y1 <= y < y0):
                nodes.append(x0 + (y - y0) * (x1 - x0) / (y1 - y0))
        nodes.sort()
        for i in range(0, len(nodes) - 1, 2):
            span(y, int(nodes[i]), int(nodes[i + 1]) + 1, color)


def line(points, width, color):
    r = width / 2
    for i in range(len(points) - 1):
        x0, y0 = points[i]
        x1, y1 = points[i + 1]
        steps = max(2, int(math.hypot(x1 - x0, y1 - y0) / max(2.0, r * 0.7)))
        for k in range(steps + 1):
            t = k / steps
            ellipse(x0 + (x1 - x0) * t, y0 + (y1 - y0) * t, r, r, color)


def poly_o(points, color, ow=5):
    polygon(points, color)
    line(points + [points[0]], ow * 2, INK)


def rrect(x0, y0, x1, y1, r, color):
    for y_ss in range(S(y0), S(y1) + 1):
        yy = y_ss / SS
        inset = 0
        if yy < y0 + r:
            d = (y0 + r) - yy
            inset = r - math.sqrt(max(0, r * r - d * d))
        elif yy > y1 - r:
            d = yy - (y1 - r)
            inset = r - math.sqrt(max(0, r * r - d * d))
        span(y_ss, S(x0 + inset), S(x1 - inset), color)


def rrect_o(x0, y0, x1, y1, r, color, ow=5):
    rrect(x0 - ow, y0 - ow, x1 + ow, y1 + ow, r + ow, INK)
    rrect(x0, y0, x1, y1, r, color)


def arc(cx, cy, rx, ry, a0, a1, width, color):
    pts = []
    steps = max(8, int(abs(a1 - a0) / 4))
    for k in range(steps + 1):
        a = math.radians(a0 + (a1 - a0) * k / steps)
        pts.append((cx + rx * math.cos(a), cy + ry * math.sin(a)))
    line(pts, width, color)


def cloud(cx, cy, scale, seed=0):
    bumps = [(-52, 8, 34), (-28, -14, 40), (2, -24, 46), (34, -12, 40),
             (56, 10, 32), (24, 18, 36), (-18, 20, 38)]
    for dx, dy, r in bumps:
        ellipse(cx + dx * scale, cy + dy * scale, (r + 5) * scale,
                (r + 5) * scale, INK)
    for dx, dy, r in bumps:
        ellipse(cx + dx * scale, cy + (dy + 5) * scale, r * scale,
                r * scale, FLUFF_S)
    for dx, dy, r in bumps:
        ellipse(cx + dx * scale, cy + dy * scale, r * scale, r * scale, FLUFF)
    arc(cx - 20 * scale, cy + 4 * scale, 22 * scale, 13 * scale,
        15, 150, max(2, 3 * scale), FLUFF_S)
    arc(cx + 26 * scale, cy - 6 * scale, 18 * scale, 11 * scale,
        20, 145, max(2, 3 * scale), FLUFF_S)


def feather(cx, cy, deg, scale=1.0):
    rot_ellipse_o(cx, cy, 34 * scale, 11 * scale, deg, FLUFF, ow=3)
    a = math.radians(deg)
    dx, dy = math.cos(a) * 34 * scale, math.sin(a) * 34 * scale
    line([(cx - dx, cy - dy), (cx + dx * 1.25, cy + dy * 1.25)], 3, FLUFF_S)


FONT = {
    "A": ["01110", "10001", "10001", "11111", "10001", "10001", "10001"],
    "B": ["11110", "10001", "10001", "11110", "10001", "10001", "11110"],
    "E": ["11111", "10000", "10000", "11110", "10000", "10000", "11111"],
    "F": ["11111", "10000", "10000", "11110", "10000", "10000", "10000"],
    "G": ["01110", "10001", "10000", "10111", "10001", "10001", "01111"],
    "H": ["10001", "10001", "10001", "11111", "10001", "10001", "10001"],
    "I": ["01110", "00100", "00100", "00100", "00100", "00100", "01110"],
    "L": ["10000", "10000", "10000", "10000", "10000", "10000", "11111"],
    "M": ["10001", "11011", "10101", "10101", "10001", "10001", "10001"],
    "N": ["10001", "11001", "10101", "10011", "10001", "10001", "10001"],
    "O": ["01110", "10001", "10001", "10001", "10001", "10001", "01110"],
    "R": ["11110", "10001", "10001", "11110", "10100", "10010", "10001"],
    "S": ["01111", "10000", "10000", "01110", "00001", "00001", "11110"],
    "T": ["11111", "00100", "00100", "00100", "00100", "00100", "00100"],
    "U": ["10001", "10001", "10001", "10001", "10001", "10001", "01110"],
    "V": ["10001", "10001", "10001", "10001", "10001", "01010", "00100"],
    "Y": ["10001", "10001", "01010", "00100", "00100", "00100", "00100"],
    ".": ["00000", "00000", "00000", "00000", "00000", "01100", "01100"],
    "!": ["00100", "00100", "00100", "00100", "00100", "00000", "00100"],
    " ": ["00000"] * 7,
}


def text_width(s, px):
    return len(s) * 6 * px - px


def draw_text(s, cx, y, px, color=INK):
    x = cx - text_width(s, px) / 2
    for ch in s:
        glyph = FONT[ch]
        for row in range(7):
            for col in range(5):
                if glyph[row][col] == "1":
                    rect(x + col * px, y + row * px,
                         x + (col + 1) * px, y + (row + 1) * px, color)
        x += 6 * px


def jagged(cx, cy, rx, ry):
    pts = []
    for i in range(14):
        a = 2 * math.pi * i / 14
        wob = 1.0 if i % 2 == 0 else 0.55
        pts.append((cx + rx * wob * math.cos(a), cy + ry * wob * math.sin(a)))
    return pts


def background():
    rect(0, 0, 1024, 712, WALL)
    for x in range(0, 1024, 128):
        rect(x, 0, x + 58, 712, WALL2)
    rect(0, 688, 1024, 716, (226, 196, 152))
    rect(0, 716, 1024, 1024, FLOOR)
    for y in (760, 822, 896, 978):
        line([(0, y), (1024, y)], 4, FLOOR2)
    for x in range(-200, 1200, 180):
        line([(512 + (x - 512) * 0.55, 716), (x, 1024)], 4, FLOOR2)
    ellipse(512, 930, 452, 104, INK)
    ellipse(512, 926, 446, 99, RUG)
    ellipse(512, 926, 398, 82, RUG2)
    ellipse(512, 926, 356, 68, RUG)
    # tilted "BEFORE" portrait of the intact sofa
    poly_o([(58, 66), (292, 44), (306, 238), (72, 260)], (150, 96, 58), 5)
    poly_o([(78, 84), (274, 66), (286, 220), (90, 240)], (214, 238, 240), 4)
    ellipse(232, 104, 24, 24, CUSH)
    rrect_o(118, 138, 248, 196, 16, SOFA, 4)
    rrect_o(104, 162, 142, 208, 12, SOFA_L, 4)
    rrect_o(224, 162, 262, 208, 12, SOFA_L, 4)
    rrect_o(140, 176, 226, 208, 10, CUSH, 4)
    draw_text("BEFORE", 184, 268, 4)
    # fluff stuck to the wall, far from the scene of the crime
    cloud(356, 118, 0.42)
    cloud(96, 348, 0.5)
    feather(408, 210, -24, 0.9)
    feather(660, 150, 18, 0.8)


def sofa():
    # legs
    rect(150, 770, 182, 828, INK)
    rect(842, 770, 874, 828, INK)
    # back
    rrect_o(112, 318, 912, 648, 58, SOFA, 6)
    rrect_o(150, 352, 492, 590, 42, SOFA_L, 5)
    rrect_o(532, 352, 874, 590, 42, SOFA_L, 5)
    for cx in (250, 392, 632, 774):
        for cy in (430, 518):
            ellipse(cx, cy, 10, 10, SOFA_D)
    # torn holes in the back cushions
    poly_o(jagged(268, 468, 96, 74), SOFA_D, 4)
    poly_o(jagged(756, 452, 88, 68), SOFA_D, 4)
    cloud(268, 452, 0.95)
    cloud(756, 436, 0.88)
    # seat base and cushions
    rrect_o(150, 600, 874, 792, 40, SOFA_D, 6)
    rrect_o(176, 596, 498, 706, 34, CUSH, 5)
    rrect_o(526, 596, 848, 706, 34, CUSH_D, 5)
    poly_o(jagged(330, 650, 110, 44), (140, 92, 40), 4)
    poly_o(jagged(700, 648, 104, 42), (120, 78, 34), 4)
    # escaped spring on the right seat
    pts = []
    for i in range(9):
        pts.append((648 + i * 15, 612 - (34 if i % 2 else 0)))
    line(pts, 7, GREY)
    line(pts, 3, (196, 198, 204))
    # arms
    rrect_o(66, 478, 224, 780, 52, SOFA, 6)
    rrect_o(800, 478, 958, 780, 52, SOFA, 6)
    ellipse_o(145, 500, 68, 34, SOFA_L, 5)
    ellipse_o(879, 500, 68, 34, SOFA_L, 5)
    poly_o(jagged(150, 622, 56, 78), SOFA_D, 4)
    cloud(146, 606, 0.72)
    poly_o(jagged(884, 640, 50, 70), SOFA_D, 4)
    cloud(886, 618, 0.66)
    # stuffing erupting either side of where the dog will sit
    cloud(330, 612, 1.05)
    cloud(700, 606, 1.0)
    cloud(512, 330, 0.8)


def dog():
    # tail sweeping out to the right, tipped with fluff
    arc(660, 820, 190, 120, -38, 78, 54, GOLD_D)
    arc(660, 820, 190, 120, -38, 78, 42, GOLD)
    cloud(828, 742, 0.55)
    # haunches
    ellipse_o(356, 842, 112, 92, GOLD, 6)
    ellipse_o(668, 842, 112, 92, GOLD, 6)
    ellipse(356, 866, 74, 58, GOLD_L)
    ellipse(668, 866, 74, 58, GOLD_L)
    # body, sitting up like a statue of innocence
    ellipse_o(512, 724, 196, 218, GOLD, 6)
    ellipse(512, 742, 94, 172, CREAM)
    polygon([(452, 640), (512, 700), (572, 640), (556, 590), (512, 622),
             (468, 590)], CREAM)
    # front legs planted squarely
    rrect_o(424, 706, 492, 916, 30, GOLD_L, 5)
    rrect_o(532, 706, 600, 916, 30, GOLD_L, 5)
    ellipse_o(458, 922, 56, 30, CREAM, 5)
    ellipse_o(566, 922, 56, 30, CREAM, 5)
    for cx in (440, 476, 548, 584):
        line([(cx, 906), (cx, 934)], 5, INK)
    # ears first, head over them
    rot_ellipse_o(356, 452, 58, 132, 16, GOLD_D, 6)
    rot_ellipse_o(668, 452, 58, 132, -16, GOLD_D, 6)
    rot_ellipse(362, 470, 32, 96, 16, GOLD)
    rot_ellipse(662, 470, 32, 96, -16, GOLD)
    # head held high
    ellipse_o(512, 438, 168, 150, GOLD, 6)
    ellipse(512, 392, 128, 96, GOLD_L)
    ellipse(414, 500, 58, 52, GOLD_L)
    ellipse(610, 500, 58, 52, GOLD_L)
    ellipse(392, 512, 34, 20, PINK)
    ellipse(632, 512, 34, 20, PINK)
    # muzzle
    ellipse_o(512, 512, 96, 64, CREAM, 5)
    ellipse_o(512, 482, 40, 28, INK, 3)
    ellipse(496, 472, 13, 8, WHITE)
    line([(512, 508), (512, 528)], 6, INK)
    # smug little smile, slightly to one side
    arc(500, 520, 44, 30, 18, 128, 7, INK)
    arc(548, 522, 26, 20, 20, 120, 6, INK)
    # eyes looking pointedly away to the left
    ellipse_o(452, 428, 33, 38, WHITE, 5)
    ellipse_o(572, 428, 33, 38, WHITE, 5)
    ellipse(438, 424, 15, 18, INK)
    ellipse(558, 424, 15, 18, INK)
    ellipse(433, 416, 5, 6, WHITE)
    ellipse(553, 416, 5, 6, WHITE)
    arc(452, 420, 36, 40, 195, 340, 7, INK)
    arc(572, 420, 36, 40, 200, 345, 7, INK)
    # eyebrows raised in theatrical surprise
    arc(452, 386, 42, 26, 200, 335, 9, GOLD_D)
    arc(572, 386, 42, 26, 205, 340, 9, GOLD_D)
    # collar and tag
    arc(512, 548, 118, 62, 24, 156, 26, RED)
    ellipse_o(512, 624, 24, 24, CUSH, 4)
    ellipse(512, 624, 9, 9, CUSH_D)
    # evidence: a fluff hat, and a tuft stuck to the cheek
    cloud(512, 292, 0.78)
    cloud(628, 548, 0.34)
    feather(404, 330, -30, 0.85)


def foreground():
    # the cushion that lost, face-down on the left
    poly_o([(64, 826), (300, 792), (344, 918), (104, 962)], CUSH, 6)
    line([(92, 842), (282, 814), (314, 900), (126, 936), (92, 842)], 5, CUSH_D)
    poly_o(jagged(206, 872, 82, 40), (140, 92, 40), 4)
    cloud(206, 856, 0.9)
    # torn fabric scraps
    poly_o([(356, 958), (430, 930), (420, 986)], SOFA_L, 4)
    poly_o([(640, 962), (716, 938), (700, 992)], SOFA, 4)
    # fluff piles and strays everywhere
    cloud(120, 972, 1.0)
    cloud(330, 982, 0.85)
    cloud(700, 978, 0.9)
    cloud(916, 966, 1.0)
    cloud(250, 742, 0.62)
    cloud(782, 724, 0.58)
    cloud(168, 700, 0.5)
    cloud(862, 812, 0.62)
    feather(300, 560, 24, 1.0)
    feather(742, 548, -20, 1.0)
    feather(612, 262, 30, 0.9)
    feather(238, 300, -14, 0.9)
    feather(884, 330, 40, 0.85)
    feather(128, 540, -36, 0.85)
    # a small hand-lettered sign, prepared in advance
    line([(838, 952), (838, 992)], 10, INK)
    poly_o([(742, 838), (948, 826), (954, 936), (748, 950)], CREAM, 6)
    draw_text("NOT", 850, 850, 7)
    draw_text("GUILTY", 850, 902, 5)


def speech():
    poly_o([(690, 190), (624, 292), (738, 206)], WHITE, 5)
    rrect_o(584, 48, 990, 214, 44, WHITE, 6)
    draw_text("NEVER MET", 787, 76, 6)
    draw_text("THIS SOFA!", 787, 138, 6)


def render():
    background()
    sofa()
    dog()
    foreground()
    speech()


def png_bytes():
    raw = bytearray()
    for y in range(1024):
        raw.append(0)
        row0 = (2 * y) * W * 3
        row1 = (2 * y + 1) * W * 3
        for x in range(1024):
            i0 = row0 + 6 * x
            i1 = row1 + 6 * x
            for c in range(3):
                total = (PIX[i0 + c] + PIX[i0 + 3 + c] +
                         PIX[i1 + c] + PIX[i1 + 3 + c])
                raw.append((total + 2) // 4)

    def chunk(kind, data):
        body = kind + data
        return (struct.pack(">I", len(data)) + body +
                struct.pack(">I", zlib.crc32(body) & 0xFFFFFFFF))

    ihdr = struct.pack(">IIBBBBB", 1024, 1024, 8, 2, 0, 0, 0)
    return (b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", ihdr) +
            chunk(b"IDAT", zlib.compress(bytes(raw), 9)) +
            chunk(b"IEND", b""))


def main():
    render()
    data = png_bytes()
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    os.makedirs(out_dir, exist_ok=True)
    path = os.path.join(out_dir, "entry.png")
    with open(path, "wb") as f:
        f.write(data)
    with open(path, "rb") as f:
        back = f.read()
    assert back == data and back[:8] == b"\x89PNG\r\n\x1a\n"
    assert len(back) <= 1048576, len(back)
    print("wrote", path, len(back), "bytes")


if __name__ == "__main__":
    main()
