"""Draws a caption-free cartoon PNG with only the Python standard library.

Scene: a frantic little alarm clock shouting through a megaphone at a huge,
blissfully asleep orange cat that has draped a paw over its nearest ear.
No text or letters appear anywhere in the picture.
"""

import math
import os
import struct
import zlib

W = H = 1024
px = bytearray(W * H * 3)


def put(x, y, color):
    if 0 <= x < W and 0 <= y < H:
        i = (y * W + x) * 3
        px[i:i + 3] = bytes(color)


def span(y, x0, x1, color):
    if 0 <= y < H:
        x0 = max(0, x0)
        x1 = min(W - 1, x1)
        if x1 >= x0:
            i = (y * W + x0) * 3
            px[i:i + (x1 - x0 + 1) * 3] = bytes(color) * (x1 - x0 + 1)


def rect(x0, y0, x1, y1, color):
    for y in range(y0, y1 + 1):
        span(y, x0, x1, color)


def ellipse(cx, cy, rx, ry, color):
    for y in range(int(cy - ry), int(cy + ry) + 1):
        t = (y - cy) / ry
        if abs(t) <= 1:
            dx = rx * math.sqrt(1 - t * t)
            span(y, int(cx - dx), int(cx + dx), color)


def circle(cx, cy, r, color):
    ellipse(cx, cy, r, r, color)


def rot_ellipse(cx, cy, rx, ry, deg, color):
    a = math.radians(deg)
    ca, sa = math.cos(a), math.sin(a)
    ext = int(math.hypot(rx, ry)) + 2
    for y in range(int(cy - ext), int(cy + ext) + 1):
        for x in range(int(cx - ext), int(cx + ext) + 1):
            dx, dy = x - cx, y - cy
            u = dx * ca + dy * sa
            v = -dx * sa + dy * ca
            if (u / rx) ** 2 + (v / ry) ** 2 <= 1:
                put(x, y, color)


def polygon(points, color):
    ys = [p[1] for p in points]
    for y in range(min(ys), max(ys) + 1):
        nodes = []
        for i in range(len(points)):
            x1, y1 = points[i]
            x2, y2 = points[(i + 1) % len(points)]
            if (y1 <= y < y2) or (y2 <= y < y1):
                nodes.append(x1 + (y - y1) * (x2 - x1) / (y2 - y1))
        nodes.sort()
        for i in range(0, len(nodes) - 1, 2):
            span(y, int(nodes[i]), int(nodes[i + 1]), color)


def line(x1, y1, x2, y2, width, color):
    steps = max(2, int(math.hypot(x2 - x1, y2 - y1)))
    for s in range(steps + 1):
        t = s / steps
        circle(x1 + (x2 - x1) * t, y1 + (y2 - y1) * t, width / 2, color)


def arc(cx, cy, r, a0, a1, width, color):
    steps = max(8, int(abs(a1 - a0) * r / 4))
    for s in range(steps + 1):
        a = a0 + (a1 - a0) * s / steps
        circle(cx + r * math.cos(a), cy + r * math.sin(a), width / 2, color)


def ring(cx, cy, r, width, color):
    arc(cx, cy, r, 0, 2 * math.pi, width, color)


# palette
INK = (43, 32, 54)
WALL_TOP = (38, 42, 84)
WALL_BOT = (74, 62, 118)
FLOOR = (92, 58, 74)
CREAM = (255, 243, 214)
TEAL = (24, 178, 178)
TEAL_D = (14, 120, 130)
RED = (238, 84, 84)
ORANGE = (247, 145, 44)
ORANGE_L = (255, 183, 92)
ORANGE_D = (205, 100, 24)
PINK = (255, 158, 170)
PURPLE = (126, 92, 196)
PURPLE_D = (96, 66, 158)
YELLOW = (255, 205, 66)
WHITE = (255, 255, 255)
SKY = (24, 28, 66)


def background():
    for y in range(760):
        t = y / 760
        c = tuple(int(WALL_TOP[i] + (WALL_BOT[i] - WALL_TOP[i]) * t)
                  for i in range(3))
        span(y, 0, W - 1, c)
    rect(0, 760, W - 1, H - 1, FLOOR)
    for x in range(-200, W, 170):  # floor boards
        line(x, H, x + 130, 760, 5, (74, 44, 60))
    # window with moon and stars, upper left
    rect(70, 60, 330, 330, INK)
    rect(86, 76, 314, 314, SKY)
    circle(255, 140, 42, YELLOW)
    circle(238, 128, 38, SKY)
    for sx, sy, sr in [(125, 115, 6), (175, 200, 5), (120, 270, 6),
                       (285, 255, 5), (205, 105, 4), (150, 160, 4)]:
        circle(sx, sy, sr, CREAM)
    rect(192, 76, 208, 314, INK)
    rect(86, 187, 314, 203, INK)
    # picture frame, upper right (a plain fish silhouette, no text)
    rect(790, 80, 950, 240, INK)
    rect(804, 94, 936, 226, (250, 226, 190))
    ellipse(862, 160, 46, 24, TEAL)
    polygon([(902, 160), (934, 132), (934, 188)], TEAL)
    circle(838, 152, 6, INK)
    # rug
    ellipse(540, 880, 470, 105, PURPLE_D)
    ellipse(540, 872, 440, 92, PURPLE)
    ellipse(540, 866, 360, 68, (150, 116, 216))


def cat():
    # cushion under the cat
    ellipse(660, 838, 350, 78, INK)
    ellipse(660, 828, 338, 70, (232, 96, 120))
    ellipse(660, 820, 300, 56, (244, 124, 144))
    # tail curling around the front, striped
    arc(685, 645, 300, math.radians(18), math.radians(158), 58, INK)
    arc(685, 645, 300, math.radians(18), math.radians(158), 45, ORANGE)
    for deg in (45, 75, 105, 135):
        a = math.radians(deg)
        x, y = 685 + 300 * math.cos(a), 645 + 300 * math.sin(a)
        line(x - 14 * math.cos(a), y - 14 * math.sin(a),
             x + 14 * math.cos(a), y + 14 * math.sin(a), 13, ORANGE_D)
    # huge body
    ellipse(700, 665, 320, 212, INK)
    ellipse(700, 665, 308, 200, ORANGE)
    ellipse(745, 720, 225, 132, ORANGE_L)  # belly light
    for bx, by, ang in [(845, 540, 55), (905, 610, 75), (925, 700, 95)]:
        rot_ellipse(bx, by, 52, 15, ang, ORANGE_D)  # body stripes
    # head
    polygon([(400, 510), (420, 375), (520, 450)], INK)   # left ear
    polygon([(410, 495), (427, 400), (500, 452)], ORANGE)
    polygon([(427, 478), (437, 422), (480, 454)], PINK)
    polygon([(600, 445), (675, 350), (695, 495)], INK)   # right ear
    polygon([(615, 445), (670, 375), (683, 480)], ORANGE)
    polygon([(635, 442), (665, 400), (671, 462)], PINK)
    circle(545, 575, 172, INK)
    circle(545, 575, 160, ORANGE)
    ellipse(545, 645, 105, 72, ORANGE_L)  # muzzle patch
    for sx in (495, 545, 595):            # forehead stripes
        line(sx, 435, sx, 482, 14, ORANGE_D)
    # blissfully closed eyes (downward curves), tiny nose, content smile
    arc(475, 565, 34, math.radians(15), math.radians(165), 11, INK)
    arc(615, 565, 34, math.radians(15), math.radians(165), 11, INK)
    polygon([(531, 612), (559, 612), (545, 630)], (214, 74, 96))
    arc(523, 630, 24, math.radians(20), math.radians(150), 8, INK)
    arc(567, 630, 24, math.radians(30), math.radians(160), 8, INK)
    ellipse(445, 630, 30, 16, PINK)       # blush
    ellipse(655, 630, 30, 16, PINK)
    for wy, tilt in [(615, -14), (640, 0), (665, 14)]:   # whiskers
        line(445, wy, 418, wy + tilt, 6, CREAM)
        line(655, wy, 755, wy + tilt, 6, CREAM)
    # front paw draped over the ear nearest the clock: not listening
    rot_ellipse(435, 448, 90, 42, -38, INK)
    rot_ellipse(435, 448, 80, 34, -38, ORANGE_L)
    for i in range(3):
        line(385 + i * 26, 418 + i * 8, 397 + i * 26, 448 + i * 8, 7, ORANGE_D)
    # sleep bubbles drifting up (no letters, just bubbles)
    for bx, by, br in [(720, 415, 17), (772, 342, 25), (838, 262, 34)]:
        ring(bx, by, br, 8, (190, 220, 255))
        circle(bx - br // 3, by - br // 3, max(4, br // 5), WHITE)


def clock():
    cx, cy, r = 190, 640, 115
    # motion arcs around the ringing bells
    for rr in (152, 180):
        arc(cx, cy - 30, rr, math.radians(190), math.radians(262), 10, YELLOW)
        arc(cx, cy - 30, rr, math.radians(282), math.radians(338), 10, YELLOW)
    # legs on tiptoe, leaning toward the cat
    line(cx - 55, cy + 105, cx - 85, cy + 190, 20, INK)
    line(cx + 55, cy + 105, cx + 80, cy + 185, 20, INK)
    ellipse(cx - 92, cy + 198, 34, 14, RED)
    ellipse(cx + 88, cy + 193, 34, 14, RED)
    # waving arm (left), fist up
    line(cx - 100, cy + 10, cx - 148, cy - 88, 22, INK)
    circle(cx - 155, cy - 100, 27, INK)
    circle(cx - 155, cy - 100, 20, TEAL)
    # bells + hammer
    line(cx - 70, cy - 95, cx - 105, cy - 140, 16, INK)
    line(cx + 70, cy - 95, cx + 105, cy - 140, 16, INK)
    rot_ellipse(cx - 118, cy - 158, 58, 36, -35, INK)
    rot_ellipse(cx - 118, cy - 158, 50, 29, -35, YELLOW)
    rot_ellipse(cx + 118, cy - 158, 58, 36, 35, INK)
    rot_ellipse(cx + 118, cy - 158, 50, 29, 35, YELLOW)
    line(cx, cy - 118, cx + 34, cy - 168, 13, INK)
    circle(cx + 40, cy - 174, 17, RED)
    # body / face
    circle(cx, cy, r + 9, INK)
    circle(cx, cy, r, TEAL)
    circle(cx, cy, r - 24, CREAM)
    for k in range(12):  # tick marks only, no numerals
        a = k * math.pi / 6
        line(cx + 82 * math.cos(a), cy + 82 * math.sin(a),
             cx + 92 * math.cos(a), cy + 92 * math.sin(a), 7, INK)
    line(cx, cy, cx + 8, cy - 62, 11, INK)          # hands near seven
    line(cx, cy, cx - 48, cy + 40, 11, INK)
    circle(cx, cy, 11, RED)
    # frantic face: wide eyes glancing at the cat, shouting mouth
    circle(cx - 38, cy - 34, 21, WHITE)
    circle(cx + 38, cy - 34, 21, WHITE)
    circle(cx - 28, cy - 34, 10, INK)
    circle(cx + 48, cy - 34, 10, INK)
    line(cx - 60, cy - 66, cx - 18, cy - 54, 10, INK)   # raised brows
    line(cx + 60, cy - 66, cx + 18, cy - 54, 10, INK)
    ellipse(cx + 6, cy + 52, 30, 38, INK)               # open shout
    ellipse(cx + 6, cy + 52, 22, 30, (150, 40, 60))
    ellipse(cx + 6, cy + 68, 15, 13, PINK)              # tongue
    # sweat drops flying off
    for sx, sy in [(cx - 150, cy - 60), (cx + 150, cy - 95), (cx - 135, cy + 55)]:
        polygon([(sx, sy - 26), (sx - 15, sy + 12), (sx + 15, sy + 12)],
                (110, 200, 255))
        circle(sx, sy + 12, 15, (110, 200, 255))
    # arm holding a big megaphone aimed at the cat's covered ear
    line(cx + 95, cy + 40, cx + 128, cy - 42, 22, INK)
    polygon([(cx + 112, cy - 78), (cx + 112, cy - 14),
             (cx + 215, cy - 150), (cx + 215, cy + 58)], INK)
    polygon([(cx + 120, cy - 70), (cx + 120, cy - 22),
             (cx + 207, cy - 138), (cx + 207, cy + 46)], RED)
    ellipse(cx + 213, cy - 46, 14, 102, INK)
    ellipse(cx + 213, cy - 46, 9, 88, (255, 170, 150))
    circle(cx + 130, cy - 44, 20, TEAL)  # gripping hand
    # three short shout lines from the megaphone mouth toward the covered ear
    for dy in (-128, -100, -72):
        line(cx + 232, cy + dy, cx + 262, cy + dy - 14, 10, YELLOW)


def write_png(path):
    raw = b"".join(b"\x00" + bytes(px[y * W * 3:(y + 1) * W * 3])
                   for y in range(H))

    def chunk(tag, data):
        return (struct.pack(">I", len(data)) + tag + data
                + struct.pack(">I", zlib.crc32(tag + data) & 0xFFFFFFFF))

    png = (b"\x89PNG\r\n\x1a\n"
           + chunk(b"IHDR", struct.pack(">IIBBBBB", W, H, 8, 2, 0, 0, 0))
           + chunk(b"IDAT", zlib.compress(raw, 9))
           + chunk(b"IEND", b""))
    with open(path, "wb") as f:
        f.write(png)


def main():
    background()
    cat()
    clock()
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    os.makedirs(out_dir, exist_ok=True)
    write_png(os.path.join(out_dir, "entry.png"))


if __name__ == "__main__":
    main()
