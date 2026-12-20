"""Build-time renderer for entry.png (Pillow, local only).

The graded program is main.py, which is standard-library only and copies
the pre-rendered entry.png: the grader's pinned Python image has no
Pillow, so drawing must never happen at grade time. Run this file locally
to regenerate entry.png byte-for-byte.
"""

import math
import random

from PIL import Image, ImageDraw, ImageFilter

S = 2  # supersample factor; final image is 1024x1024
W = H = 1024 * S


def xy(points):
    return [(x * S, y * S) for x, y in points]


def box(x0, y0, x1, y1):
    return [x0 * S, y0 * S, x1 * S, y1 * S]


def line(d, points, fill, width):
    d.line(xy(points), fill=fill, width=width * S, joint="curve")


def ellipse(d, b, **kw):
    d.ellipse(box(*b), **kw)


def poly(d, points, **kw):
    d.polygon(xy(points), **kw)


def rrect(d, b, radius, **kw):
    d.rounded_rectangle(box(*b), radius=radius * S, **kw)


def pine(d, x, base, height, colour):
    w = height * 0.34
    for i in range(3):
        y0 = base - height * (0.25 + 0.28 * i)
        ww = w * (1 - 0.24 * i)
        poly(d, [(x - ww, y0), (x + ww, y0), (x, y0 - height * 0.42)], fill=colour)
    d.rectangle(box(x - 5, base - height * 0.28, x + 5, base), fill=(74, 48, 32))


def star(d, x, y, r, colour):
    pts = []
    for i in range(10):
        ang = -math.pi / 2 + i * math.pi / 5
        rad = r if i % 2 == 0 else r * 0.45
        pts.append((x + rad * math.cos(ang), y + rad * math.sin(ang)))
    poly(d, pts, fill=colour)


def bell(d, x, y, r=13):
    ellipse(d, (x - r, y - r, x + r, y + r), fill=(250, 197, 66), outline=(176, 124, 20), width=3 * S)
    ellipse(d, (x - r * 0.35, y - r * 0.55, x + r * 0.05, y - r * 0.15), fill=(255, 236, 160))
    line(d, [(x - r * 0.7, y + r * 0.45), (x + r * 0.7, y + r * 0.45)], (176, 124, 20), 3)


def gift(d, x, y, w, h, body, ribbon, tilt=0):
    layer = Image.new("RGBA", (int((w + 30) * S), int((h + 40) * S)), (0, 0, 0, 0))
    g = ImageDraw.Draw(layer)
    g.rounded_rectangle(box(15, 22, 15 + w, 22 + h), radius=8 * S, fill=body)
    g.rectangle(box(15 + w / 2 - 9, 22, 15 + w / 2 + 9, 22 + h), fill=ribbon)
    g.rectangle(box(15, 22 + h / 2 - 8, 15 + w, 22 + h / 2 + 8), fill=ribbon)
    for sgn in (-1, 1):
        g.ellipse(box(15 + w / 2 + sgn * 26 - 16, 2, 15 + w / 2 + sgn * 26 + 16, 26),
                  outline=ribbon, width=7 * S)
    layer = layer.rotate(tilt, resample=Image.BICUBIC, expand=True)
    return layer, (int((x - 15) * S), int((y - 22) * S))


def main():
    rng = random.Random(20261220)
    img = Image.new("RGB", (W, H), (16, 32, 74))
    d = ImageDraw.Draw(img, "RGBA")

    # Night sky gradient, stars, moon with a sleepy crescent shadow.
    for y in range(1024):
        t = y / 1024
        d.line([(0, y * S), (W, y * S)],
               fill=(int(13 + 38 * t), int(28 + 52 * t), int(72 + 66 * t)))
    for _ in range(190):
        x, y = rng.uniform(0, 1024), rng.uniform(0, 560)
        r = rng.uniform(1.2, 3.4)
        ellipse(d, (x - r, y - r, x + r, y + r), fill=(255, 248, 205, rng.randint(90, 230)))
    ellipse(d, (812, 62, 962, 212), fill=(252, 240, 190))
    ellipse(d, (862, 48, 992, 198), fill=(24, 44, 96))
    star(d, 150, 108, 20, (255, 226, 110))
    star(d, 330, 70, 13, (255, 240, 170))

    # Distant pines and snowy ground.
    for x, h in [(40, 250), (120, 320), (215, 235), (880, 300), (955, 360), (790, 215)]:
        pine(d, x, 665, h, (18, 64, 58))
    poly(d, [(0, 640), (240, 600), (520, 632), (790, 598), (1024, 636),
             (1024, 1024), (0, 1024)], fill=(238, 245, 255))
    poly(d, [(0, 720), (300, 682), (650, 716), (1024, 690), (1024, 1024), (0, 1024)],
         fill=(222, 236, 252))
    for _ in range(260):
        x, y = rng.uniform(0, 1024), rng.uniform(660, 1010)
        r = rng.uniform(1, 3)
        ellipse(d, (x - r, y - r, x + r, y + r), fill=(255, 255, 255, 170))

    # Soft shadows under the actors.
    ellipse(d, (120, 838, 620, 922), fill=(170, 196, 232, 150))
    ellipse(d, (600, 820, 990, 900), fill=(170, 196, 232, 150))

    # ---- The waiting sleigh (right), loaded and going nowhere. ----
    # Runners and struts.
    line(d, [(618, 842), (918, 842), (968, 806)], (250, 197, 66), 13)
    line(d, [(618, 842), (600, 812)], (250, 197, 66), 11)
    for x in (668, 770, 872):
        line(d, [(x, 838), (x - 14, 766)], (196, 138, 30), 10)
    # Sleigh body: curved red hull with gold trim.
    poly(d, [(612, 700), (640, 792), (700, 824), (880, 824), (946, 762),
             (958, 690), (918, 664), (700, 664), (632, 678)], fill=(190, 34, 44))
    poly(d, [(612, 700), (632, 678), (700, 664), (918, 664), (958, 690),
             (950, 716), (700, 716), (624, 724)], fill=(222, 52, 58))
    line(d, [(624, 724), (700, 716), (950, 716)], (250, 197, 66), 8)
    for x in range(680, 930, 62):
        star(d, x, 766, 13, (250, 197, 66))
    # Empty seat and backrest.
    rrect(d, (846, 592, 952, 706), 26, fill=(146, 24, 36))
    rrect(d, (862, 608, 936, 690), 20, fill=(190, 34, 44))
    rrect(d, (700, 664, 910, 712), 18, fill=(120, 18, 30))
    # Gift pile in the sleigh.
    for args in [(648, 566, 104, 92, (36, 130, 84), (250, 197, 66), -7),
                 (738, 540, 118, 104, (52, 92, 190), (255, 120, 140), 5),
                 (690, 470, 96, 84, (238, 150, 40), (190, 34, 44), -4)]:
        layer, pos = gift(d, *args)
        img.paste(layer, pos, layer)
    d = ImageDraw.Draw(img, "RGBA")
    # Lantern on the sleigh front, lit and waiting.
    line(d, [(632, 690), (606, 640)], (90, 60, 30), 7)
    ellipse(d, (574, 606, 640, 672), fill=(255, 214, 92, 90))
    rrect(d, (588, 614, 626, 662), 9, fill=(255, 226, 130), outline=(90, 60, 30), width=5 * S)
    line(d, [(607, 614), (607, 600)], (90, 60, 30), 6)

    # ---- Santa, standing by the sleigh, arms crossed, tapping a boot. ----
    sx = 548
    # Boots and legs (one boot raised mid-tap).
    line(d, [(sx - 16, 716), (sx - 20, 806)], (190, 34, 44), 34)
    line(d, [(sx + 22, 716), (sx + 46, 782)], (190, 34, 44), 34)
    rrect(d, (sx - 52, 796, sx + 2, 830), 12, fill=(42, 34, 36))
    rrect(d, (sx + 26, 764, sx + 84, 796), 12, fill=(42, 34, 36))
    # Round belly, belt, coat trim.
    ellipse(d, (sx - 72, 548, sx + 78, 748), fill=(205, 40, 48))
    d.rectangle(box(sx - 66, 664, sx + 72, 700), fill=(42, 34, 36))
    rrect(d, (sx - 20, 666, sx + 24, 698), 6, outline=(250, 197, 66), width=7 * S)
    line(d, [(sx, 560), (sx, 664)], (255, 250, 240), 16)
    # Crossed arms.
    line(d, [(sx - 62, 596), (sx + 52, 652)], (180, 30, 40), 34)
    line(d, [(sx + 62, 596), (sx - 52, 652)], (205, 40, 48), 34)
    ellipse(d, (sx - 70, 636, sx - 34, 670), fill=(255, 250, 240))
    ellipse(d, (sx + 36, 636, sx + 72, 670), fill=(255, 250, 240))
    # Head, beard, hat; eyes fixed on the reindeer, one brow up.
    ellipse(d, (sx - 44, 452, sx + 46, 544), fill=(255, 205, 170))
    poly(d, [(sx - 48, 498), (sx + 48, 498), (sx + 26, 596), (sx, 616), (sx - 28, 594)],
         fill=(255, 250, 240))
    ellipse(d, (sx - 14, 506, sx + 14, 532), fill=(240, 150, 130))
    ellipse(d, (sx - 34, 484, sx - 18, 498), fill=(42, 34, 36))
    ellipse(d, (sx + 14, 484, sx + 30, 498), fill=(42, 34, 36))
    line(d, [(sx - 40, 472), (sx - 12, 466)], (255, 250, 240), 9)
    line(d, [(sx + 10, 462), (sx + 38, 470)], (255, 250, 240), 9)
    poly(d, [(sx - 52, 466), (sx + 54, 466), (sx + 86, 392), (sx + 20, 414), (sx - 30, 424)],
         fill=(205, 40, 48))
    rrect(d, (sx - 56, 452, sx + 58, 484), 15, fill=(255, 250, 240))
    ellipse(d, (sx + 68, 376, sx + 104, 412), fill=(255, 250, 240))
    # A ringing alarm clock in the snow, ignored.
    ellipse(d, (52, 862, 128, 938), fill=(255, 250, 240), outline=(190, 34, 44), width=10 * S)
    line(d, [(90, 900), (90, 874)], (42, 34, 36), 7)
    line(d, [(90, 900), (112, 912)], (42, 34, 36), 7)
    ellipse(d, (48, 842, 84, 874), fill=(250, 197, 66))
    ellipse(d, (96, 842, 132, 874), fill=(250, 197, 66))
    for ang in (-50, -25, 25, 50):
        x0 = 90 + 62 * math.sin(math.radians(ang))
        y0 = 886 - 62 * math.cos(math.radians(ang))
        x1 = 90 + 82 * math.sin(math.radians(ang))
        y1 = 886 - 82 * math.cos(math.radians(ang))
        line(d, [(x0, y0), (x1, y1)], (250, 197, 66), 7)

    # ---- The reindeer: sprawled asleep, harness half on. ----
    brown, dark, cream = (166, 106, 62), (122, 72, 40), (244, 222, 190)
    # Legs kicked out in sleep (drawn first, body over the hips).
    line(d, [(300, 782), (196, 842)], brown, 40)
    line(d, [(330, 800), (268, 878)], brown, 40)
    line(d, [(470, 790), (566, 848)], brown, 40)
    line(d, [(492, 764), (600, 790)], brown, 38)
    for x, y in [(188, 848), (262, 884), (574, 854), (608, 792)]:
        ellipse(d, (x - 26, y - 18, x + 26, y + 18), fill=(70, 46, 34))
    # Tail with a sleepy droop.
    poly(d, [(522, 690), (584, 668), (566, 730), (524, 742)], fill=cream)
    # Big round belly on its side.
    ellipse(d, (238, 624, 548, 842), fill=brown)
    ellipse(d, (292, 676, 500, 826), fill=cream)
    # Neck and head resting on a gift sack used as a pillow.
    layer, pos = gift(d, 96, 726, 150, 112, (36, 130, 84), (250, 197, 66), -6)
    img.paste(layer, pos, layer)
    d = ImageDraw.Draw(img, "RGBA")
    line(d, [(300, 668), (226, 640)], brown, 76)
    ellipse(d, (118, 548, 310, 716), fill=brown)
    # Muzzle, glowing red nose, tongue lolling out.
    ellipse(d, (104, 622, 238, 716), fill=cream)
    glow = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    gd = ImageDraw.Draw(glow)
    gd.ellipse(box(66, 596, 196, 716), fill=(255, 70, 60, 110))
    img.paste(Image.alpha_composite(img.convert("RGBA"),
                                    glow.filter(ImageFilter.GaussianBlur(26 * S))).convert("RGB"), (0, 0))
    d = ImageDraw.Draw(img, "RGBA")
    ellipse(d, (104, 626, 168, 686), fill=(232, 44, 52))
    ellipse(d, (118, 636, 140, 656), fill=(255, 150, 140))
    rrect(d, (170, 684, 212, 742), 18, fill=(244, 130, 150))
    line(d, [(190, 694), (190, 730)], (214, 92, 116), 5)
    # Closed eye: one blissful curve. Ear flopped flat.
    d.arc(box(196, 596, 262, 648), start=15, end=165, fill=(52, 34, 24), width=9 * S)
    poly(d, [(282, 584), (356, 548), (348, 616), (292, 628)], fill=dark)
    poly(d, [(296, 592), (338, 572), (332, 606), (300, 614)], fill=(244, 180, 170))
    # Antlers, one tangled with a string of lights.
    for base_x, flip in [(238, 1), (292, 1)]:
        line(d, [(base_x, 560), (base_x - 26 * flip, 452), (base_x - 8 * flip, 372)], (216, 184, 138), 17)
        line(d, [(base_x - 20 * flip, 482), (base_x - 86 * flip, 438)], (216, 184, 138), 13)
        line(d, [(base_x - 16 * flip, 430), (base_x + 44 * flip, 392)], (216, 184, 138), 13)
        line(d, [(base_x - 10 * flip, 392), (base_x - 62 * flip, 336)], (216, 184, 138), 11)
    light_pts = [(196, 470), (232, 428), (272, 404), (312, 420), (330, 462)]
    line(d, light_pts, (40, 90, 60), 5)
    for (x, y), c in zip(light_pts, [(255, 90, 90), (255, 210, 80), (110, 220, 140),
                                     (110, 180, 255), (255, 140, 200)]):
        ellipse(d, (x - 12, y - 12, x + 12, y + 12), fill=c)
    # Santa hat slipped down over one side of the head.
    poly(d, [(150, 566), (300, 540), (330, 452), (238, 486), (176, 512)], fill=(205, 40, 48))
    line(d, [(146, 572), (304, 544)], (255, 250, 240), 30)
    ellipse(d, (312, 428, 356, 472), fill=(255, 250, 240))

    # Harness, half on: chest strap buckled with bells...
    d.arc(box(252, 612, 392, 846), start=78, end=282, fill=(190, 34, 44), width=30 * S)
    for x, y in [(286, 668), (272, 730), (290, 792)]:
        bell(d, x, y)
    rrect(d, (306, 706, 348, 748), 8, outline=(250, 197, 66), width=9 * S)
    # ...belly strap unbuckled, dangling open onto the snow.
    line(d, [(452, 660), (520, 742), (506, 838), (442, 884)], (190, 34, 44), 26)
    rrect(d, (414, 862, 468, 906), 8, outline=(250, 197, 66), width=9 * S)
    bell(d, 516, 806)
    # Slack reins drooping from the harness toward the sleigh.
    rein = [(372 + 8 * i, 676 + 92 * math.sin(i / 31 * math.pi) + 0.4 * i) for i in range(32)]
    line(d, rein, (122, 72, 40), 9)
    rein2 = [(372 + 8 * i, 706 + 84 * math.sin(i / 31 * math.pi) + 0.2 * i) for i in range(32)]
    line(d, rein2, (150, 92, 52), 8)

    # Sleep bubbles drifting up: crescents, no words anywhere.
    for x, y, r in [(128, 512, 15), (92, 444, 21), (64, 362, 29)]:
        ellipse(d, (x - r, y - r, x + r, y + r), fill=(210, 232, 255, 200))
        ellipse(d, (x - r * 0.25, y - r * 1.05, x + r * 1.15, y + r * 0.75),
                fill=(40, 70, 128, 200))

    # Falling snow in front, then downscale.
    for _ in range(150):
        x, y = rng.uniform(0, 1024), rng.uniform(0, 1024)
        r = rng.uniform(2, 5.5)
        ellipse(d, (x - r, y - r, x + r, y + r), fill=(255, 255, 255, 205))
    img = img.resize((1024, 1024), Image.LANCZOS)
    img.save("entry.png", optimize=True)
    print("wrote entry.png")


if __name__ == "__main__":
    main()
