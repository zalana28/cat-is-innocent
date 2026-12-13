#!/usr/bin/env python3
"""
One Image: The Cat Is Innocent
A single-frame, flat-shape picture: a perfectly serene cat with a halo,
sitting upright beside a tipped-over pot of magenta paint. A bold trail
of magenta pawprints leads from the spill straight to the cat's one
magenta paw. The rest of the cat is pristine.

Pure standard library. Deterministic: no randomness, no clock, no network.
Writes entry.png (1024x1024) into $OUTPUT_DIR, or /output if unset.
"""

import math
import os
import struct
import zlib

W = 1024
H = 1024

# --- palette: few, high-contrast colours so the gag reads at thumbnail size
WALL = (255, 243, 214)      # warm cream
FLOOR = (222, 184, 135)     # pale wood
FLOOR_LINE = (201, 162, 108)
CAT = (74, 74, 92)          # slate-grey cat
CAT_DARK = (52, 52, 68)
CAT_LIGHT = (245, 245, 250)  # chest / muzzle / clean paw
PINK = (244, 164, 184)      # inner ears / nose
PAINT = (226, 0, 116)       # magenta paint: pot, spill, prints, guilty paw
PAINT_DARK = (176, 0, 92)
GOLD = (245, 183, 49)       # halo
WHITE = (255, 255, 255)
INK = (38, 38, 48)


class Canvas:
    def __init__(self, w, h, colour):
        self.w = w
        self.h = h
        self.px = bytearray(bytes(colour) * (w * h))

    def set(self, x, y, colour):
        if 0 <= x < self.w and 0 <= y < self.h:
            i = (y * self.w + x) * 3
            self.px[i:i + 3] = bytes(colour)

    def rect(self, x0, y0, x1, y1, colour):
        x0, x1 = max(0, int(x0)), min(self.w, int(x1))
        y0, y1 = max(0, int(y0)), min(self.h, int(y1))
        row = bytes(colour) * max(0, x1 - x0)
        for y in range(y0, y1):
            i = (y * self.w + x0) * 3
            self.px[i:i + len(row)] = row

    def ellipse(self, cx, cy, rx, ry, colour):
        for y in range(int(cy - ry), int(cy + ry) + 1):
            t = (y - cy) / ry
            if abs(t) > 1:
                continue
            dx = rx * math.sqrt(1.0 - t * t)
            self.rect(cx - dx, y, cx + dx + 1, y + 1, colour)

    def circle(self, cx, cy, r, colour):
        self.ellipse(cx, cy, r, r, colour)

    def polygon(self, points, colour):
        ys = [p[1] for p in points]
        for y in range(int(min(ys)), int(max(ys)) + 1):
            nodes = []
            n = len(points)
            for i in range(n):
                x0, y0 = points[i]
                x1, y1 = points[(i + 1) % n]
                if (y0 <= y < y1) or (y1 <= y < y0):
                    nodes.append(x0 + (y - y0) * (x1 - x0) / (y1 - y0))
            nodes.sort()
            for i in range(0, len(nodes) - 1, 2):
                self.rect(nodes[i], y, nodes[i + 1] + 1, y + 1, colour)

    def thick_line(self, x0, y0, x1, y1, width, colour):
        steps = max(2, int(math.hypot(x1 - x0, y1 - y0)) * 2)
        r = width / 2.0
        for s in range(steps + 1):
            t = s / steps
            self.circle(x0 + (x1 - x0) * t, y0 + (y1 - y0) * t, r, colour)

    def arc(self, cx, cy, rx, ry, start_deg, end_deg, width, colour):
        steps = 140
        for s in range(steps + 1):
            a = math.radians(start_deg + (end_deg - start_deg) * s / steps)
            self.circle(cx + rx * math.cos(a), cy + ry * math.sin(a),
                        width / 2.0, colour)

    def ellipse_ring(self, cx, cy, rx, ry, width, colour):
        self.arc(cx, cy, rx, ry, 0, 360, width, colour)


def pawprint(c, cx, cy, scale, angle_deg, colour):
    """One bold pawprint: a big pad plus three toe beans, rotated."""
    a = math.radians(angle_deg)
    ca, sa = math.cos(a), math.sin(a)

    def place(dx, dy, rx, ry):
        # approximate a rotated ellipse with a circle-ish blob for boldness
        x = cx + dx * ca - dy * sa
        y = cy + dx * sa + dy * ca
        c.ellipse(x, y, rx, ry, colour)

    place(0, 16 * scale, 27 * scale, 21 * scale)          # main pad
    place(-36 * scale, -14 * scale, 11 * scale, 15 * scale)  # toes
    place(0, -28 * scale, 11 * scale, 16 * scale)
    place(36 * scale, -14 * scale, 11 * scale, 15 * scale)


def draw():
    c = Canvas(W, H, WALL)

    # --- room: wall, floor, skirting line
    c.rect(0, 760, W, H, FLOOR)
    c.rect(0, 752, W, 764, FLOOR_LINE)
    for x in (140, 420, 700, 950):  # sparse floorboard seams
        c.rect(x, 770, x + 6, H, FLOOR_LINE)

    # soft rug under the cat (keeps the cat visually anchored)
    c.ellipse(650, 905, 330, 78, (250, 222, 170))
    c.ellipse_ring(650, 905, 330, 78, 7, (232, 196, 138))

    # --- the crime scene, lower left: tipped paint pot + spill
    # spill puddle
    c.ellipse(185, 905, 175, 52, PAINT)
    c.ellipse(300, 930, 90, 34, PAINT)
    c.ellipse(95, 880, 70, 30, PAINT)
    c.ellipse(150, 892, 60, 16, PAINT_DARK)
    # pot body lying on its side, mouth facing right toward the spill
    c.polygon([(70, 800), (250, 770), (265, 880), (85, 915)], (240, 240, 245))
    c.polygon([(70, 800), (250, 770), (255, 815), (75, 845)], PAINT)  # label band
    c.ellipse(258, 825, 26, 58, (210, 210, 220))   # rim
    c.ellipse(260, 825, 17, 46, PAINT)             # paint at the mouth
    c.thick_line(95, 812, 235, 785, 8, (200, 200, 212))  # pot shading edge

    # (the pawprint trail is drawn later, in the foreground, so the cat
    #  can never cover the evidence)

    # --- the cat: big, upright, centre-right, utterly serene
    # tail curled around the base (drawn first, behind the body)
    c.arc(655, 815, 235, 105, 15, 175, 46, CAT)
    c.circle(432, 872, 27, CAT_DARK)  # tail tip

    # haunches + body
    c.ellipse(545, 800, 105, 130, CAT)
    c.ellipse(765, 800, 105, 130, CAT)
    c.ellipse(655, 700, 185, 235, CAT)
    # pristine white chest
    c.ellipse(655, 730, 105, 175, CAT_LIGHT)

    # front legs straight down, side by side, very proper
    c.rect(590, 740, 645, 905, CAT)
    c.rect(668, 740, 723, 905, CAT)
    c.ellipse(617, 768, 28, 30, CAT)
    c.ellipse(695, 768, 28, 30, CAT)
    # clean paw (left, viewer's left) vs GUILTY magenta paw (right)
    c.ellipse(617, 912, 42, 26, CAT_LIGHT)
    c.ellipse(695, 912, 42, 26, PAINT)
    # toe lines on the clean paw only; the guilty paw is solid paint
    for dx in (-14, 14):
        c.thick_line(617 + dx, 896, 617 + dx, 922, 5, (190, 190, 205))
    # a drip of paint still falling from the guilty paw
    c.ellipse(728, 950, 10, 15, PAINT)
    c.circle(728, 972, 8, PAINT)

    # --- THE clue: a huge magenta pawprint trail in the foreground,
    # marching from the spill straight to the cat's guilty paw.
    trail = [
        (390, 942, 0.95, -12),
        (482, 918, 1.05, 10),
        (562, 950, 1.12, -8),
    ]
    for x, y, s, ang in trail:
        pawprint(c, x, y, s, ang, PAINT)

    # head
    # ears
    c.polygon([(515, 395), (545, 235), (640, 345)], CAT)
    c.polygon([(795, 395), (765, 235), (670, 345)], CAT)
    c.polygon([(545, 365), (560, 280), (610, 345)], PINK)
    c.polygon([(765, 365), (750, 280), (700, 345)], PINK)
    c.ellipse(655, 430, 175, 155, CAT)
    # white muzzle
    c.ellipse(655, 505, 95, 68, CAT_LIGHT)

    # serene closed eyes: calm downward arcs
    c.arc(585, 435, 42, 30, 15, 165, 13, INK)
    c.arc(725, 435, 42, 30, 15, 165, 13, INK)
    # tiny nose + small, contented mouth
    c.polygon([(638, 488), (672, 488), (655, 506)], PINK)
    c.arc(638, 505, 20, 15, 10, 160, 7, INK)
    c.arc(672, 505, 20, 15, 20, 170, 7, INK)
    # whiskers, neat and unbothered
    for dy, tilt in ((-18, -26), (0, 0), (18, 26)):
        c.thick_line(575, 500 + dy, 455, 500 + dy + tilt, 6, (170, 170, 188))
        c.thick_line(735, 500 + dy, 855, 500 + dy + tilt, 6, (170, 170, 188))
    # blush: the picture of innocence
    c.ellipse(545, 490, 30, 16, PINK)
    c.ellipse(765, 490, 30, 16, PINK)

    # halo, floating just above the ears: a little too perfect
    c.ellipse_ring(655, 205, 105, 30, 17, GOLD)
    c.ellipse_ring(655, 205, 105, 30, 6, (255, 214, 110))
    # two small sparkles by the halo
    for sx, sy in ((500, 180), (820, 165)):
        c.polygon([(sx, sy - 26), (sx + 7, sy - 7), (sx + 26, sy),
                   (sx + 7, sy + 7), (sx, sy + 26), (sx - 7, sy + 7),
                   (sx - 26, sy), (sx - 7, sy - 7)], GOLD)

    return c


def write_png(canvas, path):
    raw = bytearray()
    stride = canvas.w * 3
    for y in range(canvas.h):
        raw.append(0)  # filter: none
        raw += canvas.px[y * stride:(y + 1) * stride]

    def chunk(kind, data):
        body = kind + data
        return (struct.pack(">I", len(data)) + body
                + struct.pack(">I", zlib.crc32(body) & 0xFFFFFFFF))

    png = b"\x89PNG\r\n\x1a\n"
    png += chunk(b"IHDR", struct.pack(">IIBBBBB", canvas.w, canvas.h,
                                      8, 2, 0, 0, 0))  # 8-bit RGB
    png += chunk(b"IDAT", zlib.compress(bytes(raw), 9))
    png += chunk(b"IEND", b"")
    with open(path, "wb") as f:
        f.write(png)


def main():
    out_dir = os.environ.get("OUTPUT_DIR") or "/output"
    os.makedirs(out_dir, exist_ok=True)
    write_png(draw(), os.path.join(out_dir, "entry.png"))


if __name__ == "__main__":
    main()
