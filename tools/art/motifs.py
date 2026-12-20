"""Original symbols for focus icons. Each motif draws white shapes on a square L-mode mask.

Coordinates are given on a 0..100 grid and scaled to the mask size.
"""
import math

from PIL import ImageDraw


class Pen:
    def __init__(self, img):
        self.img = img
        self.d = ImageDraw.Draw(img)
        self.s = img.size[0] / 100.0

    def p(self, pts):
        return [(x * self.s, y * self.s) for x, y in pts]

    def poly(self, pts, fill=255):
        self.d.polygon(self.p(pts), fill=fill)

    def rect(self, x0, y0, x1, y1, fill=255):
        self.d.rectangle([x0 * self.s, y0 * self.s, x1 * self.s, y1 * self.s], fill=fill)

    def rrect(self, x0, y0, x1, y1, r, fill=255):
        self.d.rounded_rectangle([x0 * self.s, y0 * self.s, x1 * self.s, y1 * self.s], r * self.s, fill=fill)

    def ell(self, cx, cy, rx, ry=None, fill=255):
        ry = rx if ry is None else ry
        self.d.ellipse([(cx - rx) * self.s, (cy - ry) * self.s, (cx + rx) * self.s, (cy + ry) * self.s], fill=fill)

    def ring(self, cx, cy, r, w, fill=255):
        self.d.ellipse([(cx - r) * self.s, (cy - r) * self.s, (cx + r) * self.s, (cy + r) * self.s],
                       outline=fill, width=max(1, int(w * self.s)))

    def line(self, pts, w, fill=255):
        self.d.line(self.p(pts), fill=fill, width=max(1, int(w * self.s)), joint="curve")

    def arc(self, cx, cy, r, a0, a1, w, fill=255):
        self.d.arc([(cx - r) * self.s, (cy - r) * self.s, (cx + r) * self.s, (cy + r) * self.s], a0, a1,
                   fill=fill, width=max(1, int(w * self.s)))

    def pie(self, cx, cy, r, a0, a1, fill=255):
        self.d.pieslice([(cx - r) * self.s, (cy - r) * self.s, (cx + r) * self.s, (cy + r) * self.s], a0, a1, fill=fill)

    def star(self, cx, cy, r, points=5, inner=0.45, rot=-90, fill=255):
        pts = []
        for i in range(points * 2):
            rr = r if i % 2 == 0 else r * inner
            a = math.radians(rot + i * 180 / points)
            pts.append((cx + rr * math.cos(a), cy + rr * math.sin(a)))
        self.poly(pts, fill)


def tsf(p):
    # head-and-shoulders of an original tactical surface fighter
    p.poly([(50, 12), (60, 18), (62, 32), (56, 40), (44, 40), (38, 32), (40, 18)])
    p.poly([(36, 22), (24, 10), (30, 26)])           # head blade antennae
    p.poly([(64, 22), (76, 10), (70, 26)])
    p.rect(44, 40, 56, 46)
    p.poly([(14, 52), (30, 44), (70, 44), (86, 52), (82, 66), (68, 62), (64, 88), (36, 88), (32, 62), (18, 66)])
    p.poly([(8, 50), (22, 42), (30, 46), (16, 70), (6, 66)])   # shoulder blocks
    p.poly([(92, 50), (78, 42), (70, 46), (84, 70), (94, 66)])
    p.rect(45, 26, 55, 29, fill=0)                    # visor slit
    p.poly([(46, 62), (54, 62), (52, 80), (48, 80)], fill=0)


def factory(p):
    p.poly([(8, 88), (8, 50), (28, 62), (28, 50), (48, 62), (48, 50), (68, 62), (68, 30), (78, 30), (78, 14), (86, 14), (86, 88)])
    for x in (14, 34, 54):
        p.rect(x, 70, x + 8, 78, fill=0)
    p.ell(84, 8, 6, 4)
    p.ell(92, 4, 4, 3)


def construction(p):
    p.rect(20, 14, 26, 88)                            # crane mast
    p.poly([(14, 16), (92, 16), (92, 22), (14, 22)])  # jib
    p.line([(26, 14), (50, 4), (92, 16)], 3)
    p.line([(80, 22), (80, 52)], 2.5)
    p.rect(72, 52, 88, 62)
    p.rect(8, 82, 44, 90)
    for y in (30, 46, 62, 74):
        p.line([(20, y), (26, y + 8)], 2, fill=0)
    p.rect(54, 70, 92, 90)
    p.rect(58, 74, 66, 82, fill=0)
    p.rect(74, 74, 82, 82, fill=0)


def rail(p):
    p.poly([(38, 8), (62, 8), (90, 92), (10, 92)])
    p.poly([(44, 8), (56, 8), (78, 92), (22, 92)], fill=0)
    for i, y in enumerate((18, 32, 48, 66, 86)):
        w = 10 + i * 7
        p.rect(50 - w - 4, y, 50 + w + 4, y + 3 + i)


def research(p):
    from PIL import Image
    for a in (0, 60, 120):
        tmp = Image.new("L", p.img.size, 0)
        ImageDraw.Draw(tmp).ellipse([8 * p.s, 37 * p.s, 92 * p.s, 63 * p.s], outline=255, width=int(5 * p.s))
        tmp = tmp.rotate(a, resample=Image.BICUBIC)
        p.img.paste(255, (0, 0), tmp)
    p.ell(50, 50, 9)


def fortification(p):
    p.poly([(6, 90), (10, 40), (90, 40), (94, 90)])
    for x in (10, 30, 50, 70):
        p.rect(x, 26, x + 12, 40)
    p.rect(40, 62, 60, 90, fill=0)
    p.pie(50, 62, 10, 180, 360, fill=0)
    p.rect(20, 52, 30, 58, fill=0)
    p.rect(70, 52, 80, 58, fill=0)


def hive(p):
    p.poly([(4, 92), (22, 70), (38, 66), (44, 30), (48, 6), (52, 6), (56, 30), (62, 66), (78, 70), (96, 92)])
    for y, w in ((30, 4), (44, 6), (58, 8)):
        p.poly([(50 - w, y), (50 + w, y), (50 + w + 2, y + 3), (50 - w - 2, y + 3)], fill=0)
    p.ell(30, 82, 6, 3, fill=0)
    p.ell(70, 82, 6, 3, fill=0)


def laser(p):
    p.poly([(4, 96), (64, 6), (72, 10), (14, 98)])
    p.ell(70, 8, 8)
    for a in range(0, 360, 45):
        r = math.radians(a)
        p.line([(70 + 10 * math.cos(r), 8 + 10 * math.sin(r)), (70 + 18 * math.cos(r), 8 + 18 * math.sin(r))], 3)
    p.ell(26, 74, 18, 10)
    p.ell(26, 74, 7, 7, fill=0)
    p.ell(26, 74, 3, 3)


def orbital(p):
    # planet limb with a satellite in orbit
    p.pie(50, 120, 70, 200, 340)
    p.arc(50, 70, 44, 195, 345, 3)
    p.rect(42, 18, 58, 34)
    p.rect(14, 22, 38, 30)
    p.rect(62, 22, 86, 30)
    p.line([(38, 26), (62, 26)], 3)
    p.line([(50, 34), (50, 42)], 3)
    p.ell(50, 44, 4)


def diplomacy(p):
    # two clasped hands rendered as interlocking blocks
    p.poly([(4, 52), (26, 36), (50, 46), (40, 56), (30, 50), (16, 62)])
    p.poly([(96, 52), (74, 36), (50, 46), (60, 56), (70, 50), (84, 62)])
    p.poly([(30, 52), (44, 48), (70, 66), (58, 80), (38, 70)])
    for i in range(4):
        p.line([(48 + i * 5, 60 + i * 4), (56 + i * 5, 54 + i * 4)], 2.5, fill=0)
    p.rect(2, 44, 10, 70)
    p.rect(90, 44, 98, 70)


def un(p):
    p.ring(50, 46, 26, 4)
    p.line([(24, 46), (76, 46)], 3)
    p.line([(50, 20), (50, 72)], 3)
    p.arc(50, 46, 14, 270, 90, 3)
    p.arc(50, 46, 14, 90, 270, 3)
    for side in (-1, 1):
        for i in range(6):
            a = math.radians(200 - i * 22) if side < 0 else math.radians(-20 + i * 22)
            cx = 50 + 38 * math.cos(a)
            cy = 50 + 38 * math.sin(a) * 1.05 + 6
            p.ell(cx, cy, 6, 3.2)
    p.line([(30, 94), (50, 84), (70, 94)], 4)


def politics(p):
    p.poly([(50, 6), (92, 28), (8, 28)])
    p.rect(8, 30, 92, 36)
    for x in (14, 32, 50, 68, 86):
        p.rect(x - 5, 40, x + 5, 80)
    p.rect(4, 82, 96, 92)


def propaganda(p):
    p.poly([(20, 38), (60, 14), (60, 86), (20, 62)])
    p.rect(8, 38, 22, 62)
    p.rect(14, 62, 24, 84)
    for i, r in enumerate((14, 24, 34)):
        p.arc(62, 50, r, -40, 40, 4)


def refugee(p):
    p.poly([(50, 10), (94, 84), (6, 84)])
    p.poly([(50, 40), (64, 84), (36, 84)], fill=0)
    p.line([(50, 4), (50, 14)], 3)
    p.rect(2, 84, 98, 90)
    p.line([(4, 84), (20, 60)], 2)
    p.line([(96, 84), (80, 60)], 2)


def army(p):
    # combat helmet over crossed rifles
    p.line([(8, 90), (88, 22)], 5)
    p.line([(92, 90), (12, 22)], 5)
    p.rect(84, 16, 92, 26)
    p.rect(8, 16, 16, 26)
    p.pie(50, 58, 32, 180, 360)
    p.poly([(14, 56), (86, 56), (92, 64), (8, 64)])
    p.rect(26, 40, 74, 44, fill=0)


def artillery(p):
    p.ell(30, 74, 14)
    p.ell(30, 74, 6, fill=0)
    p.poly([(26, 62), (88, 16), (94, 24), (36, 72)])
    p.poly([(30, 76), (8, 92), (4, 86), (24, 70)])
    p.rect(84, 12, 96, 20)
    p.ell(66, 82, 10, 5)


def navy(p):
    p.ring(50, 16, 8, 4)
    p.rect(46, 22, 54, 84)
    p.rect(26, 34, 74, 40)
    p.arc(50, 52, 36, 20, 160, 7)
    p.poly([(10, 58), (20, 64), (8, 72)])
    p.poly([(90, 58), (80, 64), (92, 72)])


def air(p):
    p.poly([(50, 4), (56, 30), (94, 54), (94, 62), (56, 52), (54, 80), (66, 90), (66, 96), (50, 92), (34, 96), (34, 90), (46, 80), (44, 52), (6, 62), (6, 54), (44, 30)])


def nuclear(p):
    # mushroom cloud
    p.ell(50, 26, 30, 17)
    p.ell(30, 30, 14, 10)
    p.ell(70, 30, 14, 10)
    p.ell(50, 40, 22, 6, fill=0)
    p.ell(50, 40, 16, 4)
    p.poly([(42, 40), (58, 40), (64, 82), (36, 82)])
    p.ell(50, 86, 42, 9)
    p.ell(50, 62, 18, 5)


def gravity(p):
    for r, w in ((38, 3), (28, 3.5), (18, 4)):
        p.ring(50, 50, r, w)
    p.ell(50, 50, 9)
    p.line([(8, 8), (36, 36)], 3)
    p.line([(92, 92), (64, 64)], 3)
    p.poly([(36, 36), (30, 24), (24, 30)])


def intelligence(p):
    p.poly([(4, 50), (26, 28), (50, 22), (74, 28), (96, 50), (74, 72), (50, 78), (26, 72)])
    p.ell(50, 50, 20, fill=0)
    p.ell(50, 50, 13)
    p.ell(50, 50, 6, fill=0)
    p.ell(44, 44, 3)


def economy(p):
    for i, y in enumerate((80, 70, 60)):
        p.ell(30, y, 22, 7)
        p.ell(30, y - 2, 18, 5, fill=0)
        p.ell(30, y - 2, 16, 4)
    p.rect(56, 64, 66, 90)
    p.rect(70, 50, 80, 90)
    p.rect(84, 30, 94, 90)
    p.line([(54, 50), (72, 36), (82, 24), (96, 12)], 3)
    p.poly([(96, 6), (98, 18), (88, 12)])


def resources(p):
    p.poly([(10, 92), (30, 50), (44, 60), (60, 36), (90, 92)])
    p.line([(22, 30), (66, 74)], 5)
    p.poly([(10, 26), (34, 14), (40, 22), (30, 34)])
    p.ell(78, 20, 10, 14)
    p.poly([(68, 20), (78, 2), (88, 20)])


def food(p):
    p.line([(50, 92), (50, 20)], 4)
    for i in range(5):
        y = 24 + i * 12
        p.ell(40, y, 7, 4)
        p.ell(60, y, 7, 4)
    p.ell(50, 14, 5, 8)
    p.line([(20, 92), (34, 50)], 3)
    p.line([(80, 92), (66, 50)], 3)


def medicine(p):
    p.rrect(36, 8, 64, 92, 4)
    p.rrect(8, 36, 92, 64, 4)


def doctrine(p):
    p.rect(14, 10, 86, 88)
    p.rect(20, 16, 80, 82, fill=0)
    for i, y in enumerate((26, 44, 62)):
        p.poly([(30, y + 10), (50, y), (70, y + 10), (70, y + 16), (50, y + 6), (30, y + 16)])


def tactics(p):
    p.rect(6, 14, 94, 86)
    p.rect(10, 18, 90, 82, fill=0)
    p.line([(18, 70), (36, 56), (52, 62), (70, 40)], 4)
    p.poly([(64, 32), (82, 30), (76, 46)])
    for x, y in ((24, 30), (40, 34)):
        p.line([(x - 5, y - 5), (x + 5, y + 5)], 3)
        p.line([(x - 5, y + 5), (x + 5, y - 5)], 3)
    p.ell(72, 66, 6)


def alternative(p):
    p.ring(50, 50, 40, 3)
    p.ell(50, 50, 22)
    p.ell(50, 50, 16, fill=0)
    for a in range(0, 360, 30):
        r = math.radians(a)
        p.line([(50 + 24 * math.cos(r), 50 + 24 * math.sin(r)), (50 + 36 * math.cos(r), 50 + 36 * math.sin(r))], 2.5)
    p.ell(50, 50, 8)
    p.ell(50, 50, 4, fill=0)


def command(p):
    p.poly([(50, 4), (90, 20), (86, 60), (50, 96), (14, 60), (10, 20)])
    p.poly([(50, 12), (82, 25), (79, 58), (50, 88), (21, 58), (18, 25)], fill=0)
    p.star(50, 46, 22)


def reconstruction(p):
    p.poly([(6, 90), (6, 48), (30, 30), (54, 48), (54, 90)])
    p.rect(20, 62, 32, 90, fill=0)
    p.rect(38, 56, 48, 66, fill=0)
    p.poly([(60, 40), (84, 16), (94, 26), (70, 50)])
    p.line([(72, 40), (94, 70)], 6)
    p.rect(58, 82, 98, 90)


def expansion(p):
    p.poly([(8, 22), (34, 12), (66, 22), (92, 12), (92, 80), (66, 90), (34, 80), (8, 90)])
    p.poly([(34, 18), (36, 18), (36, 82), (34, 82)], fill=0)
    p.poly([(64, 24), (66, 24), (66, 86), (64, 86)], fill=0)
    p.ell(50, 40, 12, fill=0)
    p.poly([(40, 44), (60, 44), (50, 66)], fill=0)
    p.ell(50, 40, 8)
    p.ell(50, 40, 3, fill=0)


def liberation(p):
    p.poly([(48, 4), (54, 4), (56, 64), (46, 64)])
    p.poly([(48, 4), (51, 0), (54, 4)])
    p.rect(32, 62, 70, 68)
    p.rect(47, 68, 55, 88)
    p.ell(51, 92, 6)
    for x0, a in ((18, 0), (84, 0)):
        p.ring(x0, 60, 9, 4)
    p.line([(4, 78), (12, 68)], 4)
    p.line([(96, 78), (88, 68)], 4)


def radar(p):
    p.pie(44, 46, 38, 135, 315)
    p.pie(44, 46, 30, 135, 315, fill=0)
    p.line([(44, 46), (72, 18)], 4)
    p.ell(72, 18, 5)
    p.poly([(36, 54), (52, 54), (62, 92), (26, 92)])
    for r in (10, 18):
        p.arc(72, 18, r, 260, 370, 3)


def armor(p):
    p.rrect(6, 58, 94, 82, 12)
    p.rrect(12, 62, 88, 78, 8, fill=0)
    for x in (22, 38, 54, 70):
        p.ell(x + 4, 70, 5)
    p.poly([(14, 58), (22, 44), (78, 44), (86, 58)])
    p.poly([(34, 44), (38, 30), (62, 30), (68, 44)])
    p.rect(62, 34, 98, 39)


def island(p):
    p.poly([(12, 74), (30, 50), (42, 56), (56, 34), (74, 54), (88, 74)])
    p.ell(50, 76, 42, 8)
    for y in (86, 94):
        for x in (20, 50, 80):
            p.arc(x, y + 6, 10, 210, 330, 3)
    p.ell(78, 16, 9)


def independence(p):
    p.poly([(40, 44), (60, 44), (56, 92), (44, 92)])
    p.rect(34, 40, 66, 46)
    p.poly([(50, 4), (64, 26), (58, 40), (42, 40), (36, 26)])
    p.poly([(50, 14), (56, 28), (50, 36), (44, 28)], fill=0)


def generic(p):
    p.poly([(50, 4), (92, 16), (88, 58), (50, 96), (12, 58), (8, 16)])
    p.poly([(50, 14), (82, 23), (79, 56), (50, 86), (21, 56), (18, 23)], fill=0)
    p.rect(46, 24, 54, 76)
    p.rect(28, 42, 72, 50)


def heavy_laser(p):
    hive(p)


MOTIFS = {k: v for k, v in globals().items() if callable(v) and k not in ("Pen", "ImageDraw") and not k.startswith("_")}
MOTIFS.pop("heavy_laser", None)
