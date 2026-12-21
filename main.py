#!/usr/bin/env python3
"""One frame: the sky waited until the last peg clicked shut."""
import math
import os
import struct
import zlib

W = H = 1024
px = bytearray(W * H * 3)


def put(x, y, c):
    if 0 <= x < W and 0 <= y < H:
        i = (y * W + x) * 3
        px[i:i + 3] = bytes(c)


def blend(x, y, c, a):
    if 0 <= x < W and 0 <= y < H:
        i = (y * W + x) * 3
        for k in range(3):
            px[i + k] = int(px[i + k] * (1 - a) + c[k] * a)


def rect(x0, y0, x1, y1, c):
    for y in range(max(0, y0), min(H, y1)):
        row = y * W * 3
        for x in range(max(0, x0), min(W, x1)):
            i = row + x * 3
            px[i:i + 3] = bytes(c)


def ellipse(cx, cy, rx, ry, c, a=1.0):
    for y in range(int(cy - ry), int(cy + ry) + 1):
        t = (y - cy) / ry
        if abs(t) > 1:
            continue
        half = rx * math.sqrt(1 - t * t)
        for x in range(int(cx - half), int(cx + half) + 1):
            if a >= 1:
                put(x, y, c)
            else:
                blend(x, y, c, a)


def disc(cx, cy, r, c, a=1.0):
    ellipse(cx, cy, r, r, c, a)


def ring(cx, cy, r, thick, c):
    for y in range(int(cy - r - thick), int(cy + r + thick) + 1):
        for x in range(int(cx - r - thick), int(cx + r + thick) + 1):
            d = math.hypot(x - cx, y - cy)
            if r - thick <= d <= r + thick:
                put(x, y, c)


def line(x0, y0, x1, y1, thick, c):
    steps = max(2, int(math.hypot(x1 - x0, y1 - y0)) * 2)
    for s in range(steps + 1):
        t = s / steps
        disc(x0 + (x1 - x0) * t, y0 + (y1 - y0) * t, thick / 2, c)


def poly(pts, c, a=1.0):
    ys = [p[1] for p in pts]
    for y in range(int(min(ys)), int(max(ys)) + 1):
        xs = []
        for i in range(len(pts)):
            x0, y0 = pts[i]
            x1, y1 = pts[(i + 1) % len(pts)]
            if (y0 <= y < y1) or (y1 <= y < y0):
                xs.append(x0 + (y - y0) * (x1 - x0) / (y1 - y0))
        xs.sort()
        for i in range(0, len(xs) - 1, 2):
            for x in range(int(xs[i]), int(xs[i + 1]) + 1):
                if a >= 1:
                    put(x, y, c)
                else:
                    blend(x, y, c, a)


def outline_poly(pts, thick, c):
    for i in range(len(pts)):
        x0, y0 = pts[i]
        x1, y1 = pts[(i + 1) % len(pts)]
        line(x0, y0, x1, y1, thick, c)


INK = (38, 42, 58)
# ---- sky: sunshine on the left, betrayal rolling in from the right ----
for y in range(800):
    for x in range(W):
        t = x / W
        top = (126 + int(70 * t), 196 - int(70 * t), 232 - int(60 * t))
        bot = (205 - int(55 * t), 238 - int(70 * t), 246 - int(55 * t))
        f = y / 800
        put(x, y, tuple(int(top[k] + (bot[k] - top[k]) * f) for k in range(3)))
# sun, still smugly shining over the dry half of the garden
for ang in range(0, 360, 30):
    r0, r1 = 108, 150
    line(150 + r0 * math.cos(math.radians(ang)), 150 + r0 * math.sin(math.radians(ang)),
         150 + r1 * math.cos(math.radians(ang)), 150 + r1 * math.sin(math.radians(ang)), 13, (250, 196, 64))
disc(150, 150, 92, (255, 214, 84))
disc(150, 150, 92, (255, 214, 84))
ring(150, 150, 92, 5, (238, 172, 52))
ellipse(118, 132, 13, 18, INK)          # sun's eyes, glancing right
ellipse(182, 132, 13, 18, INK)
disc(124, 126, 5, (255, 255, 255))
disc(188, 126, 5, (255, 255, 255))
for s in range(21):                      # flat, unimpressed mouth
    t = s / 20
    disc(112 + 76 * t, 196 + 10 * math.sin(t * math.pi), 6, (196, 128, 40))
# ---- the storm cloud, parked precisely over the washing ----
for cx, cy, rx, ry in [(560, 150, 210, 105), (720, 118, 240, 125), (880, 155, 200, 110),
                       (650, 205, 230, 95), (830, 215, 215, 92), (985, 205, 130, 85)]:
    ellipse(cx, cy + 16, rx, ry, (72, 80, 102))
for cx, cy, rx, ry in [(560, 138, 205, 100), (720, 104, 235, 120), (880, 142, 195, 105),
                       (650, 192, 225, 90), (830, 202, 210, 88), (985, 194, 125, 80)]:
    ellipse(cx, cy, rx, ry, (96, 106, 132))
for cx, cy, rx, ry in [(640, 92, 130, 55), (810, 78, 150, 60), (930, 112, 105, 48)]:
    ellipse(cx, cy, rx, ry, (124, 134, 160))
# cloud's guilty little eyes, looking down at its target
ellipse(742, 168, 17, 23, (245, 248, 255))
ellipse(806, 168, 17, 23, (245, 248, 255))
disc(742, 180, 8, INK)
disc(806, 180, 8, INK)
line(716, 148, 762, 132, 11, INK)        # raised, caught-in-the-act brows
line(832, 148, 786, 132, 11, INK)
ellipse(774, 222, 26, 15, INK)           # small "oops" mouth
# ---- garden ----
rect(0, 790, W, H, (104, 184, 96))
for y in range(790, H):
    f = (y - 790) / 234
    rect(0, y, W, y + 1, (104 - int(26 * f), 184 - int(34 * f), 96 - int(20 * f)))
ellipse(512, 1010, 620, 90, (86, 162, 82))
for gx in range(18, W, 46):              # grass tufts
    line(gx, 1006, gx - 9, 972, 6, (70, 150, 70))
    line(gx + 8, 1008, gx + 16, 976, 6, (80, 162, 76))
for fx, fy, fc in [(70, 905, (244, 114, 140)), (150, 955, (255, 205, 84)), (905, 930, (244, 114, 140)),
                   (965, 975, (255, 205, 84)), (330, 985, (255, 255, 255))]:
    for ang in range(0, 360, 72):
        disc(fx + 15 * math.cos(math.radians(ang)), fy + 15 * math.sin(math.radians(ang)), 12, fc)
    disc(fx, fy, 9, (250, 170, 50))
# fence behind, dry side only
for fx in range(8, 430, 62):
    rect(fx, 668, fx + 34, 806, (226, 196, 150))
    poly([(fx, 668), (fx + 17, 640), (fx + 34, 668)], (226, 196, 150))
rect(0, 706, 430, 728, (206, 174, 126))
rect(0, 756, 430, 778, (206, 174, 126))
# ---- clothesline poles and the sagging line ----
for pole_x in (96, 928):
    rect(pole_x - 11, 330, pole_x + 11, 830, (122, 88, 60))
    line(pole_x - 58, 362, pole_x + 58, 362, 15, (122, 88, 60))
    disc(pole_x, 330, 17, (96, 68, 46))
line_pts = []
for s in range(81):
    t = s / 80
    line_pts.append((96 + 832 * t, 356 + 64 * math.sin(t * math.pi)))
for i in range(len(line_pts) - 1):
    line(*line_pts[i], *line_pts[i + 1], 6, (70, 76, 92))


def peg(x, y, c=(244, 160, 60)):
    rect(int(x - 8), int(y - 6), int(x + 8), int(y + 30), c)
    rect(int(x - 8), int(y + 8), int(x + 8), int(y + 14), INK)


def garment(pts, c):
    poly(pts, c)
    outline_poly(pts, 7, INK)


# striped towel, still dry and cheerful on the sunny end
garment([(150, 380), (292, 398), (284, 612), (158, 596)], (250, 250, 246))
for i, sc in enumerate([(238, 96, 96), (250, 196, 84), (92, 178, 220), (238, 96, 96)]):
    yy = 438 + i * 42
    poly([(154, yy), (290, yy + 16), (288, yy + 38), (156, yy + 22)], sc)
peg(168, 382)
peg(272, 398)
# little socks, blissfully unaware
for sx, sc in [(330, (255, 205, 84)), (392, (140, 220, 160))]:
    garment([(sx, 408), (sx + 44, 412), (sx + 44, 486), (sx + 78, 512),
             (sx + 70, 548), (sx + 8, 540), (sx, 500)], sc)
    peg(sx + 22, 406)
# THE white shirt: hung one second ago, already betrayed
shirt = [(512, 420), (596, 428), (668, 386), (724, 452), (656, 500),
         (650, 680), (516, 672), (510, 500), (442, 458), (470, 392)]
garment(shirt, (252, 252, 250))
ellipse(584, 442, 42, 24, (226, 232, 240))            # collar shadow
poly([(516, 672), (650, 680), (648, 640), (518, 632)], (232, 238, 246))
for by in (500, 552, 604):
    disc(584, by, 7, (150, 164, 184))
# first fat drop has landed: a spreading wet blotch + splash crown
ellipse(606, 472, 56, 40, (168, 196, 226))
ellipse(574, 494, 40, 30, (150, 182, 218))
ellipse(636, 448, 32, 24, (186, 210, 236))
for ang in range(-160, -15, 24):
    ex = 606 + 64 * math.cos(math.radians(ang))
    ey = 460 + 50 * math.sin(math.radians(ang))
    line(606, 464, ex, ey, 8, (96, 166, 230))
    disc(ex, ey, 10, (96, 166, 230))
disc(606, 466, 16, (70, 140, 216))
peg(530, 418, (238, 96, 96))
peg(640, 426, (238, 96, 96))
# bedsheet on the far end, catching the first spots
garment([(742, 402), (900, 376), (908, 640), (756, 664)], (196, 226, 250))
for sx, sy in [(790, 470), (848, 428), (872, 540), (806, 590)]:
    ellipse(sx, sy, 30, 22, (140, 182, 226))
peg(762, 400)
peg(882, 378)


def raindrop(x, y, size, c=(84, 158, 232)):
    poly([(x, y - size * 1.7), (x - size * 0.72, y + size * 0.25),
          (x + size * 0.72, y + size * 0.25)], c)
    disc(x, y + size * 0.28, size * 0.72, c)
    disc(x - size * 0.26, y + size * 0.34, size * 0.2, (220, 240, 255))


# the second drop, enormous, falling exactly on the shirt
raindrop(612, 356, 34)
line(612, 268, 612, 300, 9, (150, 200, 240))
# a few advance scouts, only over the laundry, nowhere else
for dx, dy, ds in [(520, 330, 17), (700, 318, 19), (790, 344, 16),
                   (868, 312, 18), (452, 362, 14), (660, 282, 15)]:
    raindrop(dx, dy, ds)
# ---- the owner, frozen mid-peg, realization arriving ----
# legs and shoes
line(452, 852, 436, 962, 44, (64, 84, 140))
line(516, 852, 540, 962, 44, (64, 84, 140))
ellipse(428, 974, 42, 17, (52, 52, 66))
ellipse(552, 974, 42, 17, (52, 52, 66))
# torso in a mustard jumper
garment([(408, 690), (560, 690), (576, 872), (396, 872)], (240, 170, 52))
poly([(408, 690), (560, 690), (566, 748), (402, 748)], (226, 150, 40))
# left arm down, still holding the empty laundry basket
line(420, 716, 330, 822, 40, (240, 170, 52))
disc(326, 830, 24, (244, 190, 148))
poly([(238, 842), (420, 842), (396, 962), (262, 962)], (186, 132, 84))
outline_poly([(238, 842), (420, 842), (396, 962), (262, 962)], 8, INK)
for bx in range(272, 404, 33):
    line(bx, 850, bx - 8, 954, 7, (150, 102, 60))
line(244, 894, 414, 894, 8, (150, 102, 60))
rect(232, 830, 426, 852, (150, 102, 60))
# right arm stretched up: the last peg has JUST clicked onto the shirt
line(548, 712, 628, 560, 40, (240, 170, 52))
line(628, 560, 648, 452, 34, (244, 190, 148))
disc(650, 444, 23, (244, 190, 148))
# head, tilted up at the cloud
disc(484, 606, 96, (244, 190, 148))
ring(484, 606, 96, 6, INK)
ellipse(392, 612, 20, 28, (244, 190, 148))   # ear
# hair bun + fringe
disc(404, 522, 42, (84, 52, 40))
for hx, hy, hr in [(430, 528, 46), (484, 512, 52), (540, 530, 44), (566, 566, 34)]:
    disc(hx, hy, hr, (84, 52, 40))
ellipse(484, 528, 88, 36, (84, 52, 40))
# wide eyes locked upward on the falling drop
ellipse(448, 604, 27, 34, (255, 255, 255))
ellipse(524, 604, 27, 34, (255, 255, 255))
ring(448, 604, 27, 5, INK)
ring(524, 604, 27, 5, INK)
disc(456, 584, 12, INK)
disc(532, 584, 12, INK)
disc(460, 580, 4, (255, 255, 255))
disc(536, 580, 4, (255, 255, 255))
line(416, 548, 470, 538, 12, INK)            # brows shot up
line(502, 538, 556, 548, 12, INK)
ellipse(486, 634, 10, 16, (226, 164, 120))   # nose
ellipse(486, 678, 24, 30, (120, 52, 52))     # the "oh no" mouth
ellipse(486, 692, 15, 14, (196, 96, 96))
ellipse(414, 656, 24, 15, (244, 150, 130), 0.65)
ellipse(556, 656, 24, 15, (244, 150, 130), 0.65)
# one drop lands on the owner's forehead too, for good measure
raindrop(548, 486, 15)
for ang in range(-150, -25, 30):
    disc(548 + 30 * math.cos(math.radians(ang)), 500 + 24 * math.sin(math.radians(ang)),
         7, (96, 166, 230))
# cat under the sheet, already leaving
ellipse(846, 912, 74, 42, (70, 70, 84))
disc(916, 878, 36, (70, 70, 84))
poly([(892, 852), (900, 816), (922, 846)], (70, 70, 84))
poly([(924, 848), (944, 820), (948, 858)], (70, 70, 84))
ellipse(906, 874, 8, 11, (255, 214, 84))
ellipse(934, 874, 8, 11, (255, 214, 84))
disc(906, 878, 4, INK)
disc(934, 878, 4, INK)
for s in range(17):                          # tail up, offended
    t = s / 16
    disc(782 - 44 * t, 900 - 96 * t + 30 * t * t, 13, (70, 70, 84))
for lx in (806, 884):
    line(lx, 940, lx, 982, 20, (70, 70, 84))
# puddle already forming under the shirt, nowhere else
ellipse(612, 992, 130, 24, (120, 180, 228))
ellipse(612, 988, 84, 15, (160, 206, 242))
for s in range(41):
    t = s / 40 * 2 * math.pi
    disc(612 + 52 * math.cos(t), 990 + 11 * math.sin(t), 3, (220, 240, 255))


def chunk(tag, data):
    return (struct.pack(">I", len(data)) + tag + data
            + struct.pack(">I", zlib.crc32(tag + data) & 0xFFFFFFFF))


raw = b"".join(b"\x00" + bytes(px[y * W * 3:(y + 1) * W * 3]) for y in range(H))
png = (b"\x89PNG\r\n\x1a\n"
       + chunk(b"IHDR", struct.pack(">IIBBBBB", W, H, 8, 2, 0, 0, 0))
       + chunk(b"IDAT", zlib.compress(raw, 9))
       + chunk(b"IEND", b""))
out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
os.makedirs(out_dir, exist_ok=True)
with open(os.path.join(out_dir, "entry.png"), "wb") as f:
    f.write(png)
print("wrote entry.png", len(png), "bytes")
