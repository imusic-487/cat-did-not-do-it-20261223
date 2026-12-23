#!/usr/bin/env python3
"""The Cat Clearly Did Not Knock Over That Mug.

Procedurally draws a single square illustration with PIL: a ginger cat
sitting very innocently beside a toppled mug and a puddle of coffee.
Deterministic (fixed seed), no network, writes entry.png (1024x1024).
"""

import math
import os
import random

from PIL import Image, ImageDraw, ImageFilter, ImageFont

S = 2            # supersampling factor; scene is designed in 1024-space
W = 1024
rng = random.Random(20261223)


def b(box):
    return [v * S for v in box]


def p(points):
    return [(x * S, y * S) for x, y in points]


def ell(d, box, **kw):
    d.ellipse(b(box), **kw)


def rrect(d, box, radius, **kw):
    d.rounded_rectangle(b(box), radius=radius * S, **kw)


def poly(d, points, **kw):
    d.polygon(p(points), **kw)


def line(d, points, width=3, **kw):
    d.line(p(points), width=max(1, int(width * S)), joint="curve", **kw)


def arc(d, box, start, end, width=3, **kw):
    d.arc(b(box), start, end, width=max(1, int(width * S)), **kw)


def bezier(p0, p1, p2, p3, n=40):
    pts = []
    for i in range(n + 1):
        t = i / n
        u = 1 - t
        x = u**3 * p0[0] + 3 * u * u * t * p1[0] + 3 * u * t * t * p2[0] + t**3 * p3[0]
        y = u**3 * p0[1] + 3 * u * u * t * p1[1] + 3 * u * t * t * p2[1] + t**3 * p3[1]
        pts.append((x, y))
    return pts


def blob(cx, cy, rx, ry, wobble=0.16, n=42, seed=7):
    r = random.Random(seed)
    phases = [r.uniform(0, math.tau) for _ in range(3)]
    pts = []
    for i in range(n):
        a = math.tau * i / n
        f = 1.0 + wobble * (
            0.55 * math.sin(3 * a + phases[0])
            + 0.3 * math.sin(5 * a + phases[1])
            + 0.15 * math.sin(8 * a + phases[2])
        )
        pts.append((cx + rx * f * math.cos(a), cy + ry * f * math.sin(a)))
    return pts


def font(size, italic=True):
    names = (
        [
            "/usr/share/fonts/truetype/liberation/LiberationSerif-Italic.ttf",
            "/usr/share/fonts/truetype/dejavu/DejaVuSerif.ttf",
        ]
        if italic
        else [
            "/usr/share/fonts/truetype/liberation/LiberationSerif-Regular.ttf",
            "/usr/share/fonts/truetype/dejavu/DejaVuSerif.ttf",
        ]
    )
    for name in names:
        try:
            return ImageFont.truetype(name, int(size * S))
        except OSError:
            continue
    return ImageFont.load_default()


def vertical_gradient(top, bottom, y0=0, y1=W):
    strip = Image.new("RGB", (1, 256))
    for i in range(256):
        t = i / 255
        strip.putpixel(
            (0, i),
            tuple(int(top[c] + (bottom[c] - top[c]) * t) for c in range(3)),
        )
    return strip.resize((W * S, (y1 - y0) * S))


def soft_ellipse(canvas, box, color, alpha, blur):
    layer = Image.new("RGBA", canvas.size, (0, 0, 0, 0))
    d = ImageDraw.Draw(layer)
    ell(d, box, fill=color + (alpha,))
    layer = layer.filter(ImageFilter.GaussianBlur(blur * S))
    canvas.alpha_composite(layer)


# ---------------------------------------------------------------- background
def draw_background(img):
    img.paste(vertical_gradient((252, 231, 196), (240, 198, 152), 0, 660), (0, 0))
    bg = Image.new("RGBA", img.size, (0, 0, 0, 0))
    d = ImageDraw.Draw(bg)

    # shelf with jars, upper left
    rrect(d, [36, 196, 316, 214], 6, fill=(168, 116, 78, 255))
    jars = [
        (58, 118, 104, 196, (214, 226, 214)),
        (118, 96, 172, 196, (238, 214, 178)),
        (186, 128, 232, 196, (196, 214, 206)),
        (244, 106, 300, 196, (232, 196, 170)),
    ]
    for x0, y0, x1, y1, col in jars:
        rrect(d, [x0, y0, x1, y1], 12, fill=col + (255,))
        rrect(d, [x0 + 6, y0 - 12, x1 - 6, y0 + 6], 6, fill=(150, 104, 72, 255))
        ell(d, [x0 + 10, y0 + 18, x0 + 26, y1 - 30], fill=(255, 255, 255, 90))

    # little framed fish picture
    rrect(d, [58, 300, 216, 468], 8, fill=(150, 104, 72, 255))
    rrect(d, [72, 314, 202, 454], 4, fill=(250, 240, 218, 255))
    ell(d, [96, 362, 168, 410], fill=(120, 178, 186, 255))
    poly(d, [(164, 386), (192, 364), (192, 408)], fill=(120, 178, 186, 255))
    ell(d, [108, 378, 118, 388], fill=(60, 60, 60, 255))
    arc(d, [96, 396, 150, 428], 15, 150, 4, fill=(90, 150, 160, 255))

    # window, upper right, with sun and a plant on the sill
    rrect(d, [688, 58, 978, 452], 10, fill=(255, 248, 230, 255))
    rrect(d, [706, 76, 960, 434], 6, fill=(206, 233, 224, 255))
    ell(d, [806, 96, 916, 206], fill=(255, 238, 170, 255))
    ell(d, [726, 250, 850, 306], fill=(255, 255, 255, 170))
    ell(d, [852, 300, 952, 348], fill=(255, 255, 255, 150))
    line(d, [(833, 76), (833, 434)], 12, fill=(255, 248, 230, 255))
    line(d, [(706, 255), (960, 255)], 12, fill=(255, 248, 230, 255))
    rrect(d, [672, 434, 994, 458], 8, fill=(238, 222, 196, 255))
    # curtain
    curtain = [(688, 58), (758, 58)]
    for i in range(9):
        curtain.append((742 - 16 * math.sin(i * 1.4), 110 + i * 42))
    curtain.append((688, 452))
    poly(d, curtain, fill=(244, 183, 150, 235))
    # plant pot on sill
    poly(d, [(896, 386), (952, 386), (942, 436), (906, 436)], fill=(196, 106, 76, 255))
    for ang, ln in [(-70, 66), (-40, 84), (-12, 92), (18, 80), (48, 62)]:
        a = math.radians(ang - 90)
        tip = (924 + ln * math.cos(a), 388 + ln * math.sin(a))
        mid = (924 + ln * 0.55 * math.cos(a) - 10, 388 + ln * 0.55 * math.sin(a))
        line(d, bezier((924, 390), mid, mid, tip, 16), 9, fill=(96, 152, 96, 255))
        ell(d, [tip[0] - 14, tip[1] - 9, tip[0] + 14, tip[1] + 9],
            fill=(116, 172, 110, 255))

    # hanging plant, top-left corner
    for i in range(7):
        x = 26 + i * 26
        ln = 70 + 46 * math.sin(i * 1.1) ** 2
        line(d, bezier((x, -6), (x - 14, ln * 0.5), (x + 16, ln * 0.7), (x, ln), 20),
             6, fill=(104, 158, 100, 255))
        for t in (0.35, 0.6, 0.85, 1.0):
            lx = x + 12 * math.sin(t * 5 + i)
            ly = ln * t
            ell(d, [lx - 13, ly - 8, lx + 13, ly + 8], fill=(124, 180, 114, 255))

    bg = bg.filter(ImageFilter.GaussianBlur(2.2 * S))
    img.alpha_composite(bg)

    # window light rays
    rays = Image.new("RGBA", img.size, (0, 0, 0, 0))
    rd = ImageDraw.Draw(rays)
    poly(rd, [(720, 90), (960, 90), (700, 700), (430, 700)], fill=(255, 244, 200, 34))
    poly(rd, [(960, 200), (960, 440), (820, 760), (640, 760)], fill=(255, 244, 200, 26))
    img.alpha_composite(rays.filter(ImageFilter.GaussianBlur(18 * S)))

    # tiled backsplash
    d = ImageDraw.Draw(img)
    d.rectangle(b([0, 548, W, 656]), fill=(198, 216, 198, 255))
    for x in range(0, W + 1, 86):
        line(d, [(x, 548), (x, 656)], 3, fill=(172, 194, 174, 255))
    line(d, [(0, 602), (W, 602)], 3, fill=(172, 194, 174, 255))
    d.rectangle(b([0, 548, W, 558]), fill=(255, 255, 255, 60))


def draw_table(img):
    img.paste(vertical_gradient((196, 138, 88), (150, 96, 58), 656, W), (0, 656 * S))
    d = ImageDraw.Draw(img, "RGBA")
    # plank seams (perspective-ish spacing)
    for y in (716, 790, 878, 972):
        line(d, [(0, y), (W, y)], 4, fill=(120, 74, 42, 160))
        line(d, [(0, y + 5), (W, y + 5)], 2, fill=(232, 182, 128, 110))
    # wood grain
    r = random.Random(11)
    for _ in range(46):
        y = r.uniform(668, 1010)
        amp = r.uniform(2, 6)
        ph = r.uniform(0, math.tau)
        pts = [(x, y + amp * math.sin(x / 130 + ph)) for x in range(-20, W + 21, 40)]
        line(d, pts, r.choice([2, 2, 3]), fill=(128, 80, 46, r.randint(40, 95)))
    for cx, cy in [(150, 750), (905, 700), (520, 985)]:
        for rad in (16, 11, 6):
            ell(d, [cx - rad * 1.7, cy - rad, cx + rad * 1.7, cy + rad],
                outline=(122, 76, 44, 120), width=2 * S)
    # counter front edge
    d.rectangle(b([0, 1002, W, W]), fill=(122, 76, 46, 255))
    line(d, [(0, 1002), (W, 1002)], 3, fill=(236, 190, 138, 160))


# ------------------------------------------------------------------- coffee
COFFEE = (88, 50, 28)
COFFEE_LIGHT = (138, 88, 50)


def draw_coffee(img):
    d = ImageDraw.Draw(img, "RGBA")
    # main puddle + a tongue reaching toward the cat
    poly(d, blob(792, 908, 205, 60, 0.15, seed=5), fill=COFFEE + (255,))
    poly(d, blob(618, 884, 86, 27, 0.2, seed=9), fill=COFFEE + (255,))
    poly(d, blob(770, 896, 150, 38, 0.18, seed=13), fill=COFFEE_LIGHT + (120,))
    poly(d, blob(726, 886, 74, 18, 0.2, seed=17), fill=(196, 142, 92, 110))
    # specular streaks
    for box in ([668, 884, 760, 896], [812, 918, 902, 928], [596, 876, 646, 884]):
        ell(d, box, fill=(255, 240, 214, 130))
    # splash droplets
    r = random.Random(23)
    for _ in range(26):
        a = r.uniform(0, math.tau)
        dist = r.uniform(1.02, 1.35)
        x = 792 + 205 * dist * math.cos(a)
        y = 908 + 60 * dist * math.sin(a)
        if y > 992 or x > 1006 or x < 470:
            continue
        rad = r.uniform(3, 9)
        ell(d, [x - rad, y - rad * 0.72, x + rad, y + rad * 0.72],
            fill=COFFEE + (235,))
    # incriminating paw prints trailing from the puddle to the cat
    for cx, cy, ang, sc in [(602, 964, -14, 1.0), (532, 980, 12, 0.9)]:
        for dx, dy, rad in [(0, 6, 11), (-15, -6, 6), (-5, -12, 6),
                            (6, -12, 6), (15, -5, 6)]:
            a = math.radians(ang)
            x = cx + (dx * math.cos(a) - dy * math.sin(a)) * sc
            y = cy + (dx * math.sin(a) + dy * math.cos(a)) * sc
            ell(d, [x - rad * sc, y - rad * 0.8 * sc, x + rad * sc, y + rad * 0.8 * sc],
                fill=COFFEE + (215,))


def draw_note(img):
    layer = Image.new("RGBA", (330 * S, 128 * S), (0, 0, 0, 0))
    d = ImageDraw.Draw(layer)
    # soft shadow baked into the layer
    rrect(d, [10, 14, 322, 122], 6, fill=(90, 55, 30, 90))
    layer = layer.filter(ImageFilter.GaussianBlur(4 * S))
    d = ImageDraw.Draw(layer)
    rrect(d, [4, 4, 316, 114], 6, fill=(255, 250, 234, 255))
    line(d, [(4, 30), (316, 30)], 2, fill=(240, 214, 178, 255))
    f = font(29)
    d.text((22 * S, 34 * S), "It was like that", font=f, fill=(96, 70, 52, 255))
    d.text((22 * S, 72 * S), "when I got here.", font=f, fill=(96, 70, 52, 255))
    # tiny paw doodle
    for dx, dy, rad in [(0, 5, 8), (-11, -4, 4.5), (-4, -9, 4.5),
                        (4, -9, 4.5), (11, -4, 4.5)]:
        ell(d, [282 + dx - rad, 84 + dy - rad * 0.8, 282 + dx + rad, 84 + dy + rad * 0.8],
            fill=(196, 140, 96, 255))
    layer = layer.rotate(5, resample=Image.BICUBIC, expand=True)
    img.alpha_composite(layer, (26 * S, 862 * S))


# ---------------------------------------------------------------------- cat
GINGER = (233, 146, 74)
GINGER_DARK = (198, 104, 46)
GINGER_LIGHT = (250, 186, 114)
CREAM = (255, 239, 216)
INK = (74, 44, 30)


def body_points():
    # pear-shaped sitting body, parametric
    pts = []
    for i in range(61):
        t = i / 60                      # 0 top -> 1 bottom, right side
        y = 520 + 415 * t
        half = 118 + 112 * math.sin(math.pi * (0.16 + 0.72 * t)) ** 1.15
        pts.append((407 + half, y))
    for i in range(60, -1, -1):
        t = i / 60
        y = 520 + 415 * t
        half = 118 + 112 * math.sin(math.pi * (0.16 + 0.72 * t)) ** 1.15
        pts.append((407 - half, y))
    return pts


def draw_cat(img):
    d = ImageDraw.Draw(img, "RGBA")

    # drooped, guilty ears (behind head)
    for ear, inner in (
        ([(300, 268), (158, 196), (222, 392)], [(278, 272), (196, 232), (234, 352)]),
        ([(514, 268), (656, 190), (592, 392)], [(536, 272), (618, 226), (580, 352)]),
    ):
        poly(d, ear, fill=GINGER + (255,))
        line(d, ear + [ear[0]], 5, fill=GINGER_DARK + (255,))
        poly(d, inner, fill=(244, 166, 152, 255))

    # body + head base
    poly(d, body_points(), fill=GINGER + (255,))
    ell(d, [192, 228, 622, 606], fill=GINGER + (255,))
    # cheek fluff
    for side in (-1, 1):
        cx = 407 + side * 205
        for k in range(4):
            y = 420 + k * 42
            poly(d, [(cx - side * 26, y - 24), (cx + side * 34, y + 6),
                     (cx - side * 20, y + 30)], fill=GINGER + (255,))

    # fur texture strokes, clipped to body+head minus face features
    mask = Image.new("L", img.size, 0)
    md = ImageDraw.Draw(mask)
    poly(md, body_points(), fill=255)
    ell(md, [192, 228, 622, 606], fill=255)
    ell(md, [288, 448, 526, 600], fill=0)          # muzzle
    ell(md, [258, 352, 392, 512], fill=0)          # eyes
    ell(md, [422, 352, 556, 512], fill=0)
    fur = Image.new("RGBA", img.size, (0, 0, 0, 0))
    fd = ImageDraw.Draw(fur)
    r = random.Random(42)
    placed = 0
    while placed < 1500:
        x = r.uniform(180, 635)
        y = r.uniform(235, 930)
        if mask.getpixel((int(x * S), int(y * S))) == 0:
            continue
        ang = math.radians(r.uniform(55, 125))
        ln = r.uniform(9, 20)
        col = GINGER_DARK if r.random() < 0.55 else GINGER_LIGHT
        line(fd, [(x, y), (x + ln * math.cos(ang), y + ln * math.sin(ang))],
             2.4, fill=col + (r.randint(36, 78),))
        placed += 1
    img.alpha_composite(fur)
    d = ImageDraw.Draw(img, "RGBA")

    # tabby stripes: forehead, cheeks, body sides
    for dx, ln in [(-72, 44), (-36, 56), (0, 62), (36, 56), (72, 44)]:
        x = 407 + dx
        line(d, bezier((x, 252), (x + dx * 0.08, 252 + ln * 0.5),
                       (x + dx * 0.14, 252 + ln * 0.8), (x + dx * 0.18, 252 + ln), 14),
             11, fill=GINGER_DARK + (210,))
    for side in (-1, 1):
        for k, y in enumerate((452, 492, 532)):
            x0 = 407 + side * 208
            line(d, bezier((x0, y), (x0 - side * 34, y + 4),
                           (x0 - side * 58, y + 10), (x0 - side * (84 - k * 12), y + 16), 14),
                 10, fill=GINGER_DARK + (190,))
        for k, y in enumerate((640, 712, 784)):
            x0 = 407 + side * (196 - k * 8)
            line(d, bezier((x0, y), (x0 - side * 40, y + 16),
                           (x0 - side * 66, y + 30), (x0 - side * 88, y + 52), 14),
                 13, fill=GINGER_DARK + (170,))

    # cream chest bib
    ell(d, [306, 548, 508, 800], fill=CREAM + (255,))

    # front legs pressed neatly together (very well-behaved, obviously)
    for x0, x1 in [(322, 396), (418, 492)]:
        rrect(d, [x0, 676, x1, 916], 34, fill=GINGER + (255,))
        line(d, [(x0 + 8, 700), (x0 + 8, 880)], 5, fill=GINGER_DARK + (110,))
        ell(d, [x0 - 8, 880, x1 + 8, 936], fill=CREAM + (255,))   # paw
        for tx in (x0 + 22, x0 + 48):
            line(d, [(tx, 902), (tx, 926)], 4, fill=(206, 160, 120, 255))
    # tail wrapped around the front of the paws, striped, cream tip
    tail = bezier((602, 842), (648, 934), (436, 962), (252, 914), 48)
    for i, (x, y) in enumerate(tail):
        rad = 29 - 5 * i / len(tail)
        col = CREAM if i > len(tail) * 0.87 else GINGER
        ell(d, [x - rad, y - rad * 0.8, x + rad, y + rad * 0.8], fill=col + (255,))
    for i in range(4, len(tail) - 8, 7):
        x, y = tail[i]
        line(d, [(x - 6, y - 22), (x + 8, y + 20)], 11, fill=GINGER_DARK + (200,))

    # one hind paw peeking out, with a suspicious coffee drop beside it
    ell(d, [528, 866, 648, 934], fill=GINGER + (255,))
    ell(d, [556, 884, 648, 934], fill=CREAM + (255,))
    for tx in (584, 610):
        line(d, [(tx, 902), (tx, 926)], 4, fill=(206, 160, 120, 255))
    ell(d, [522, 928, 540, 942], fill=COFFEE + (255,))

    # muzzle
    ell(d, [296, 462, 518, 596], fill=CREAM + (255,))
    ell(d, [262, 500, 356, 566], fill=(248, 170, 150, 70))   # blush
    ell(d, [458, 500, 552, 566], fill=(248, 170, 150, 70))

    # huge innocent eyes, pupils glancing sideways at the evidence
    for cx in (325, 489):
        ell(d, [cx - 63, 356, cx + 63, 508], fill=(255, 252, 244, 255))
        ell(d, [cx - 54, 364, cx + 54, 500], fill=(88, 160, 94, 255))
        ell(d, [cx - 54, 364, cx + 54, 440], fill=(64, 128, 74, 120))
        px = cx + 17                      # the guilty sideways glance
        ell(d, [px - 21, 392, px + 21, 474], fill=(34, 26, 22, 255))
        ell(d, [px - 16, 396, px + 4, 424], fill=(255, 255, 255, 255))
        ell(d, [px + 8, 448, px + 20, 464], fill=(255, 255, 255, 200))
        arc(d, [cx - 63, 350, cx + 63, 500], 185, 355, 9, fill=INK + (255,))
        arc(d, [cx - 58, 392, cx + 58, 512], 25, 155, 4, fill=INK + (140,))
    # raised, pleading eyebrows
    for cx, tilt in [(325, -10), (489, 10)]:
        line(d, bezier((cx - 56, 338 + tilt), (cx - 20, 312), (cx + 24, 310),
                       (cx + 58, 334 - tilt), 20), 10, fill=GINGER_DARK + (255,))

    # nose + tiny pursed mouth
    poly(d, [(382, 508), (432, 508), (407, 534)], fill=(233, 118, 124, 255))
    ell(d, [390, 510, 408, 520], fill=(255, 190, 190, 200))
    line(d, [(407, 534), (407, 546)], 5, fill=INK + (255,))
    arc(d, [372, 532, 408, 566], 15, 165, 6, fill=INK + (255,))
    arc(d, [406, 532, 442, 566], 15, 165, 6, fill=INK + (255,))

    # whiskers
    for side in (-1, 1):
        for k, dy in enumerate((-16, 2, 20)):
            x0 = 407 + side * 62
            y0 = 522 + dy
            tip = (407 + side * (196 + k * 10), y0 + dy * 1.6 - 6)
            mid = (407 + side * 140, y0 + dy * 0.7)
            line(d, bezier((x0, y0), mid, mid, tip, 20), 3.4,
                 fill=(255, 250, 238, 225))


# ---------------------------------------------------------------------- mug
def draw_mug(img):
    layer = Image.new("RGBA", (470 * S, 350 * S), (0, 0, 0, 0))
    d = ImageDraw.Draw(layer, "RGBA")
    RED = (206, 62, 52)
    RED_DARK = (164, 42, 38)
    RED_LIGHT = (232, 104, 88)

    # handle loop rising above the tipped body
    ell(d, [238, 18, 402, 168], outline=RED_DARK + (255,), width=30 * S)
    ell(d, [238, 18, 402, 168], outline=RED + (255,), width=20 * S)

    # body
    rrect(d, [96, 108, 416, 306], 30, fill=RED + (255,))
    # cream stripes clipped to the body
    mask = Image.new("L", layer.size, 0)
    md = ImageDraw.Draw(mask)
    rrect(md, [96, 108, 416, 306], 30, fill=255)
    stripes = Image.new("RGBA", layer.size, (0, 0, 0, 0))
    sd = ImageDraw.Draw(stripes)
    for row, y in enumerate((158, 208, 258)):
        for x in range(196 + (row % 2) * 34, 420, 68):
            ell(sd, [x - 15, y - 15, x + 15, y + 15], fill=CREAM + (255,))
    sd.rectangle(b([96, 268, 416, 306]), fill=RED_DARK + (70,))      # shade
    sd.rectangle(b([96, 116, 416, 142]), fill=RED_LIGHT + (110,))    # highlight
    clipped = Image.composite(stripes.split()[3],
                              Image.new("L", layer.size, 0), mask)
    stripes.putalpha(clipped)
    layer.alpha_composite(stripes)
    d = ImageDraw.Draw(layer, "RGBA")

    # base end (right)
    ell(d, [378, 108, 448, 306], fill=RED_DARK + (255,))
    ell(d, [392, 126, 442, 288], fill=(140, 34, 32, 255))
    # mouth (left), facing the viewer, coffee still inside
    ell(d, [44, 92, 172, 322], fill=CREAM + (255,))
    ell(d, [58, 106, 158, 308], fill=RED + (255,))
    ell(d, [70, 118, 148, 296], fill=COFFEE + (255,))
    ell(d, [80, 138, 112, 226], fill=COFFEE_LIGHT + (170,))
    arc(d, [76, 128, 144, 290], 100, 250, 6, fill=(210, 160, 110, 200))

    layer = layer.resize((int(layer.width * 0.9), int(layer.height * 0.9)),
                         Image.LANCZOS)
    layer = layer.rotate(15, resample=Image.BICUBIC, expand=True)
    img.alpha_composite(layer, (528 * S, 566 * S))

    # the last of the coffee escaping toward the puddle
    d = ImageDraw.Draw(img, "RGBA")
    poly(d, [(622, 806), (648, 812), (676, 888), (642, 890)], fill=COFFEE + (255,))
    line(d, [(636, 814), (658, 880)], 5, fill=COFFEE_LIGHT + (220,))


def render():
    img = Image.new("RGBA", (W * S, W * S), (252, 231, 196, 255))
    draw_background(img)
    draw_table(img)
    soft_ellipse(img, [168, 872, 668, 968], (70, 40, 22), 110, 16)   # cat shadow
    soft_ellipse(img, [596, 786, 1000, 902], (70, 40, 22), 100, 14)  # mug shadow
    draw_coffee(img)
    draw_note(img)
    draw_cat(img)
    draw_mug(img)

    # warm glow + vignette
    soft_ellipse(img, [560, -260, 1240, 420], (255, 226, 160), 70, 90)
    vig = Image.new("RGBA", img.size, (0, 0, 0, 0))
    vd = ImageDraw.Draw(vig)
    vd.rectangle([0, 0, W * S, W * S], fill=(66, 36, 20, 120))
    hole = Image.new("L", img.size, 0)
    hd = ImageDraw.Draw(hole)
    hd.ellipse(b([-90, -70, W + 90, W + 70]), fill=255)
    hole = hole.filter(ImageFilter.GaussianBlur(120 * S))
    vig.putalpha(Image.composite(Image.new("L", img.size, 0),
                                 Image.new("L", img.size, 120), hole))
    img.alpha_composite(vig)

    return img.convert("RGB").resize((W, W), Image.LANCZOS)


def main():
    image = render()
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR")
    candidates = []
    if out_dir:
        candidates.append(os.path.join(out_dir, "entry.png"))
    candidates.append("entry.png")
    last_error = None
    for path in candidates:
        try:
            parent = os.path.dirname(os.path.abspath(path))
            os.makedirs(parent, exist_ok=True)
            image.save(path, format="PNG", optimize=True)
            return
        except OSError as exc:  # fall back to the repo-relative path
            last_error = exc
    raise last_error


if __name__ == "__main__":
    main()
