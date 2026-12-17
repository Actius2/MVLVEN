"""Hand-built vector emblems for unit counters.

Every emblem is drawn in a 76x42 design space (the left half of a large unit icon) and
rendered supersampled, so the same drawing serves the 76x42 counter and the 30x12 map icon.
Shapes are original silhouettes; `cut` strokes become dark panel lines inside the shape.
"""
import numpy as np
from PIL import Image, ImageDraw, ImageFilter

from materials import INK

DW, DH = 76, 42  # design space
SS = 8           # supersampling


class Pen:
    def __init__(self, W, H, scale=1.0, ox=0.0, oy=0.0, min_px=0.0):
        self.W, self.H, self.k, self.ox, self.oy, self.min_px = W, H, scale, ox, oy, min_px
        self.body = Image.new("L", (W * SS, H * SS), 0)
        self.cut = Image.new("L", (W * SS, H * SS), 0)
        self.db, self.dc = ImageDraw.Draw(self.body), ImageDraw.Draw(self.cut)

    def _p(self, pts):
        return [((x * self.k + self.ox) * SS, (y * self.k + self.oy) * SS) for x, y in pts]

    def _d(self, cut, erase=False):
        if cut:
            return self.dc, 0 if erase else 255
        return self.db, 0 if erase else 255

    def poly(self, pts, cut=False, erase=False):
        d, f = self._d(cut, erase)
        d.polygon(self._p(pts), fill=f)

    def ell(self, x0, y0, x1, y1, cut=False, erase=False):
        d, f = self._d(cut, erase)
        (a, b), (c, e) = self._p([(x0, y0), (x1, y1)])
        d.ellipse([a, b, c, e], fill=f)

    def ring(self, x0, y0, x1, y1, w, cut=True):
        d, f = self._d(cut)
        (a, b), (c, e) = self._p([(x0, y0), (x1, y1)])
        d.ellipse([a, b, c, e], outline=f, width=max(1, round(self._w(w) * SS)))

    def rect(self, x0, y0, x1, y1, r=0, cut=False, erase=False):
        d, f = self._d(cut, erase)
        (a, b), (c, e) = self._p([(x0, y0), (x1, y1)])
        d.rounded_rectangle([a, b, c, e], radius=r * self.k * SS, fill=f)

    def _w(self, w):
        return max(w * self.k, self.min_px)

    def line(self, pts, w, cut=False, erase=False, cap=True):
        d, f = self._d(cut, erase)
        P = self._p(pts)
        ww = self._w(w) * SS
        d.line(P, fill=f, width=max(1, round(ww)), joint="curve")
        if cap:
            for x, y in (P[0], P[-1]):
                d.ellipse([x - ww / 2, y - ww / 2, x + ww / 2, y + ww / 2], fill=f)

    def masks(self):
        b = np.asarray(self.body.resize((self.W, self.H), Image.LANCZOS)).astype(np.float32) / 255
        c = np.asarray(self.cut.resize((self.W, self.H), Image.LANCZOS)).astype(np.float32) / 255
        return np.clip(b, 0, 1), np.clip(c, 0, 1) * np.clip(b, 0, 1)


def curve(p0, p1, p2, n=16):
    """quadratic bezier points"""
    t = np.linspace(0, 1, n)[:, None]
    P = (1 - t) ** 2 * np.array(p0) + 2 * (1 - t) * t * np.array(p1) + t ** 2 * np.array(p2)
    return [tuple(v) for v in P]


def mirror(pts, cx=38):
    return [(2 * cx - x, y) for x, y in pts]


# ---------------------------------------------------------------- human armour / aircraft

def tracks(p, x0, x1, y0=31, y1=38, wheels=6):
    p.rect(x0, y0, x1, y1, r=3.5)
    p.line([(x0 + 3, (y0 + y1) / 2 + 0.5), (x1 - 3, (y0 + y1) / 2 + 0.5)], 0.7, cut=True)
    for i in range(wheels):
        cx = x0 + 4.5 + i * (x1 - x0 - 9) / (wheels - 1)
        p.ell(cx - 1, y0 + 3.3, cx + 1, y0 + 5.3, cut=True)


def mbt(p):
    tracks(p, 8, 66)
    p.poly([(7, 30), (13, 24), (62, 24), (69, 28), (65, 32), (10, 32)])
    p.poly([(22, 24), (26, 17), (46, 15.5), (53, 19), (51, 24)])
    p.rect(30, 12.5, 37, 16.5, r=1)
    p.line([(50, 19), (73, 18.4)], 1.8)
    p.rect(66, 17, 70, 19.8)
    p.line([(12, 27), (60, 27)], 0.6, cut=True)
    p.line([(28, 21), (48, 20)], 0.6, cut=True)


def ifv(p):
    tracks(p, 8, 64)
    p.poly([(7, 32), (7, 20), (11, 17), (52, 17), (66, 26), (64, 32)])
    p.poly([(28, 17), (31, 12), (43, 12), (46, 17)])
    p.line([(44, 14.2), (66, 13.4)], 1.1)
    p.rect(10, 20, 15, 29, cut=True)
    p.line([(18, 21), (46, 21)], 0.6, cut=True)
    for x in (20, 26, 32):
        p.rect(x, 22.5, x + 3, 24.5, cut=True)


def sp_howitzer(p):
    tracks(p, 8, 64)
    p.poly([(7, 32), (7, 26), (12, 23), (60, 23), (66, 27), (63, 32)])
    p.poly([(12, 23), (14, 12), (40, 12), (45, 23)])
    p.line([(40, 15.5), (71, 5)], 2.1)
    p.rect(67, 3.5, 72, 7.3)
    p.line([(18, 15), (36, 15)], 0.6, cut=True)
    p.rect(30, 17, 37, 21, cut=True)


def towed_gun(p):
    p.line([(30, 31), (5, 37.5)], 2.4)
    p.line([(30, 33), (9, 39)], 1.6)
    p.poly([(3, 35), (7.5, 34), (8, 40), (3, 40)])
    p.line([(33, 24), (71, 10)], 2.0)
    p.line([(33, 23), (50, 17)], 3.4)
    p.poly([(28, 18), (39, 15.5), (41, 28), (30, 29.5)])
    p.ell(26, 25, 40, 39)
    p.ring(28.2, 27.2, 37.8, 36.8, 0.8)
    p.ell(31.5, 30.5, 34.5, 33.5, cut=True)


def mlrs(p):
    tracks(p, 8, 66)
    p.poly([(7, 32), (7, 26), (12, 23), (62, 23), (67, 27), (64, 32)])
    p.poly([(48, 23), (50, 15), (60, 15), (66, 23)])
    p.poly([(52, 17), (59, 17), (62.5, 21.5), (52, 21.5)], cut=True)
    p.line([(22, 23), (30, 17)], 2)
    p.poly([(9, 21), (41, 9), (44.5, 17), (12.5, 29)])
    for t in (0.33, 0.66):
        a = (9 + (12.5 - 9) * t, 21 + (29 - 21) * t)
        b = (41 + (44.5 - 41) * t, 9 + (17 - 9) * t)
        p.line([a, b], 0.6, cut=True)


def rocket_truck(p):
    p.rect(6, 25, 64, 30)
    p.poly([(50, 30), (50, 16), (59, 16), (66, 23), (66, 30)])
    p.poly([(53, 18.5), (58, 18.5), (62.5, 23), (53, 23)], cut=True)
    for x in (8, 19, 51):
        p.ell(x, 27.5, x + 9, 36.5)
        p.ell(x + 3.3, 30.8, x + 5.7, 33.2, cut=True)
    p.line([(26, 25), (33, 19)], 2)
    p.poly([(8, 20), (42, 9), (45, 16), (11, 27)])
    p.line([(9.5, 23.5), (43.5, 12.5)], 0.6, cut=True)


def attack_heli(p):
    p.line([(10, 11.5), (74, 11.5)], 1.5)
    p.rect(42, 11, 46, 17)
    p.poly([(31, 26), (31, 19.5), (5, 20.5), (5, 23.5)])
    p.poly([(3, 13), (8, 13), (11, 22), (5, 23)])
    p.poly([(28, 19), (47, 16.5), (57, 18.5), (65, 23), (61, 27.5), (44, 29), (30, 27)])
    p.poly([(48, 18.5), (56.5, 20), (62, 23.5), (48, 23.5)], cut=True)
    p.line([(36, 27.5), (54, 27.5)], 1.8)
    p.rect(38, 27, 47, 31, r=1.5)
    p.line([(60, 27.5), (66, 31)], 1.1)
    p.line([(36, 29), (34, 34)], 1)
    p.line([(56, 28.5), (57, 34)], 1)
    p.line([(32, 34.5), (60, 34.5)], 1.1)


def scout_heli(p):
    p.line([(14, 10.5), (70, 10.5)], 1.3)
    p.rect(47, 10, 50, 15)
    p.poly([(41, 18), (8, 21), (8, 23), (41, 25)])
    p.poly([(5, 15), (10, 15), (11, 23), (7, 23.5)])
    p.ell(36, 14, 62, 31)
    p.line([(52, 15), (56, 30)], 0.8, cut=True)
    p.line([(42, 30), (41, 36)], 1.1)
    p.line([(56, 30), (57, 36)], 1.1)
    p.line([(35, 36), (63, 36), (66, 33.5)], 1.3)


def uav(p):  # top view flying wing
    p.poly([(38, 3), (42, 11), (71, 28), (68, 32), (44, 26), (41, 36), (35, 36), (32, 26), (8, 32), (5, 28), (34, 11)])
    p.ell(35.5, 9, 40.5, 15, cut=True)
    p.line([(38, 17), (38, 33)], 0.6, cut=True)
    p.line([(20, 24.5), (32, 19)], 0.6, cut=True)
    p.line([(56, 24.5), (44, 19)], 0.6, cut=True)


def dagger_wings(p):
    for side in (1, -1):
        f = (lambda pts: pts) if side == 1 else mirror
        p.poly(f([(34, 15), (22, 10), (6, 8), (13, 13), (4, 14.5), (12, 18), (6, 20.5), (17, 22), (34, 23)]))
        for a, b in (((30, 15.5), (14, 13)), ((30, 18.5), (12, 18)), ((30, 21.5), (17, 22))):
            p.line(f([a, b]), 0.55, cut=True)
    p.poly([(38, 1), (41, 6), (41, 26), (38, 30), (35, 26), (35, 6)])
    p.line([(38, 6), (38, 26)], 0.5, cut=True)
    p.rect(29, 26, 47, 28.8, r=1)
    p.rect(36.3, 28.8, 39.7, 35.5)
    p.ell(35, 34.5, 41, 40)


# ---------------------------------------------------------------- TSF family

def tsf_bust(p):  # support / leader: TSF upper body, jump units over the shoulders
    for f in ((lambda q: q), mirror):
        p.poly(f([(24, 20), (12, 3), (16, 1), (29, 17)]))
        p.line(f([(14.5, 5), (20, 13)]), 0.6, cut=True)
    p.poly([(26, 20), (50, 20), (48, 32), (43, 41), (33, 41), (28, 32)])
    for f in ((lambda q: q), mirror):
        p.poly(f([(9, 21), (16, 15), (29, 15), (30, 28), (20, 31), (8, 28)]))
        p.line(f([(11, 24), (29, 21)]), 0.6, cut=True)
        p.poly(f([(12, 30), (20, 30), (19.5, 41), (13, 41)]))
        p.line(f([(12.5, 35), (19.5, 35)]), 0.6, cut=True)
    p.rect(34.5, 14, 41.5, 20)
    p.poly([(32, 6), (44, 6), (46.5, 11), (43, 16), (33, 16), (29.5, 11)])
    p.line([(42, 6.5), (46, 0)], 1.0)
    p.line([(33, 10.5), (43, 10.5)], 1.2, cut=True)
    p.line([(38, 21), (38, 31)], 0.6, cut=True)
    p.line([(30, 25), (46, 25)], 0.6, cut=True)
    p.line([(31, 33), (45, 33)], 0.6, cut=True)


def tsf_crossed_blades(p):  # special forces
    for f in ((lambda q: q), mirror):
        p.poly(f([(8, 37), (61, 4), (66, 2.5), (63.5, 7), (10.5, 40)]))
        p.line(f([(14, 30), (20, 39)]), 1.6)
        p.line(f([(4, 41), (12, 36)]), 2.2)
    p.ell(25, 10, 51, 36)
    p.ring(27.5, 12.5, 48.5, 33.5, 0.7)
    p.poly([(32, 15), (44, 15), (46.5, 21), (43, 29), (33, 29), (29.5, 21)], erase=True)
    p.poly([(33, 16), (43, 16), (45.5, 21), (42.3, 28), (33.7, 28), (30.5, 21)])
    p.line([(33, 20.5), (43, 20.5)], 1.1, cut=True)
    p.line([(36, 16), (32, 8)], 1.1)
    p.line([(40, 16), (44, 8)], 1.1)


def royal_guard(p):  # samurai-crested TSF helm
    p.ell(16, -10, 60, 17)
    p.ell(20, -16, 56, 11, erase=True)
    p.poly([(31, 11), (45, 11), (47.5, 19), (43.5, 27), (32.5, 27), (28.5, 19)])
    p.rect(35.5, 6, 40.5, 12)
    for f in ((lambda q: q), mirror):
        p.poly(f([(21, 15), (30, 12.5), (30.5, 24), (24, 25)]))
    p.poly([(22, 26), (54, 26), (51, 35), (25, 35)])
    p.poly([(26, 35), (50, 35), (47, 41), (29, 41)])
    for y in (29, 32, 38):
        p.line([(24, y), (52, y)], 0.55, cut=True)
    p.line([(32, 18), (44, 18)], 1.3, cut=True)
    p.line([(38, 20), (38, 26)], 0.6, cut=True)


def waves(p, y=34, amp=1.6, n=4, x0=2, x1=74, thick=3.2):
    pts = [(x, y + amp * np.sin((x - x0) / (x1 - x0) * n * 2 * np.pi)) for x in np.linspace(x0, x1, 60)]
    p.poly(pts + [(x1, y + thick + 4), (x0, y + thick + 4)])
    pts2 = [(x, y + 4.5 + amp * np.sin((x - x0) / (x1 - x0) * n * 2 * np.pi + 1.4)) for x in np.linspace(x0, x1, 60)]
    p.line(pts2, 0.7, cut=True, cap=False)


def asa(p):  # amphibious assault mech wading
    waves(p, 34)
    p.ell(16, 6, 54, 34)
    p.poly([(44, 10), (58, 12), (60, 20), (48, 24)])
    p.line([(48, 15.5), (58, 16.5)], 1.1, cut=True)
    p.line([(46, 23), (60, 25), (73, 24)], 3.4)
    p.line([(20, 24), (12, 30), (8, 27)], 3)
    p.line([(22, 13), (36, 9)], 0.6, cut=True)
    p.line([(19, 21), (44, 19)], 0.6, cut=True)
    p.poly([(22, 3), (25, 3), (26, 8), (22, 8)])
    p.poly([(28, 7), (34, 2), (42, 2), (45, 8)])
    p.line([(33, 5), (41, 5)], 0.9, cut=True)


def landing_craft(p):  # ASA support
    waves(p, 32)
    p.poly([(6, 18), (60, 18), (71, 25), (66, 33), (10, 33)])
    p.poly([(10, 18), (12, 10), (24, 10), (26, 18)])
    p.rect(17, 4, 19, 10)
    p.line([(13, 13.5), (23, 13.5)], 1, cut=True)
    for x in (32, 44):
        p.rect(x, 11, x + 9, 18)
        p.line([(x, 14.5), (x + 9, 14.5)], 0.5, cut=True)
    p.line([(10, 25), (66, 25)], 0.6, cut=True)


def tsa(p):  # squat tactical surface attacker
    p.poly([(9, 22), (19, 12), (52, 11), (66, 19), (62, 28), (13, 28)])
    p.ell(27, 6, 41, 16)
    p.line([(30, 10.5), (39, 10.5)], 1, cut=True)
    p.line([(54, 20), (74, 19.5)], 2.6)
    p.line([(54, 25), (71, 25.5)], 2)
    for x in (16, 42):
        p.poly([(x, 27), (x + 8, 27), (x + 10, 37), (x + 11, 40), (x - 2, 40), (x - 1, 37)])
        p.line([(x - 1, 37), (x + 10, 37)], 0.6, cut=True)
    p.line([(14, 20), (60, 19)], 0.6, cut=True)
    p.line([(26, 13), (24, 27)], 0.6, cut=True)


def tsa_carrier(p):  # TSA support: cargo pod on legs
    p.poly([(10, 22), (18, 17), (58, 17), (66, 22), (62, 28), (14, 28)])
    p.rect(14, 4, 56, 17, r=1.5)
    for x in (24, 34, 44):
        p.line([(x, 6), (x, 15)], 0.6, cut=True)
    p.line([(16, 10.5), (54, 10.5)], 0.6, cut=True)
    p.ell(56, 17, 66, 25)
    p.line([(59, 21), (64, 21)], 0.9, cut=True)
    for x in (16, 42):
        p.poly([(x, 27), (x + 8, 27), (x + 10, 37), (x + 11, 40), (x - 2, 40), (x - 1, 37)])


def xg70(p):  # strategic fortress: armoured hull, twin bow cannons, underslung arms
    p.poly([(2, 24), (8, 15), (28, 11), (33, 4), (48, 4), (53, 11), (64, 13), (70, 19), (64, 28), (40, 32), (8, 31)])
    p.poly([(60, 13), (76, 14.5), (76, 17), (64, 18.5)])
    p.poly([(60, 22), (76, 23), (76, 25.5), (62, 27)])
    p.poly([(12, 29), (22, 29), (26, 38), (21, 41), (18, 35)])
    p.poly([(40, 30), (50, 29), (56, 37), (51, 41), (46, 34)])
    p.line([(10, 21), (60, 20)], 0.6, cut=True)
    p.line([(30, 11.5), (54, 11.5)], 0.6, cut=True)
    p.line([(28, 12), (24, 30)], 0.6, cut=True)
    p.ell(35, 14, 47, 26, cut=True)
    p.ell(37.5, 16.5, 44.5, 23.5)
    p.rect(36, 6.5, 45, 9, cut=True)


# ---------------------------------------------------------------- BETA

def legs(p, xs, top, foot=40, w=1.4, spread=3):
    mid = sum(xs) / len(xs)
    for x in xs:
        d = spread if x >= mid else -spread
        knee = (x + d * 1.4, top + (foot - top) * 0.3 - 2)
        p.line([(x, top), knee, (x + d * 0.6, foot)], w)
        p.line([(x + d * 0.6, foot), (x + d * 1.3, foot)], w * 0.8)


def beta_soldier(p):
    legs(p, (24, 31, 36), 28, w=2.4, spread=2)
    p.ell(14, 12, 44, 32)
    p.ell(34, 2, 66, 26)
    p.line(curve((48, 22), (62, 30), (58, 39)), 3.2)
    p.line([(58, 39), (62, 40)], 1.5)
    for i in range(7):
        a = np.pi * (0.15 + 0.1 * i)
        x, y = 50 + 14 * np.cos(a - 0.6), 14 + 10 * np.sin(a - 0.6)
        p.line([(x, y), (x - 1.2, y - 3)], 0.7, cut=True)
    p.line(curve((40, 18), (52, 24), (64, 14)), 0.7, cut=True)


def beta_warrior(p):
    legs(p, (16, 24, 32), 26, w=1.5)
    p.ell(6, 4, 42, 30)
    for cx, cy, r in ((14, 12, 2.2), (22, 9, 1.8), (30, 13, 2.4), (18, 20, 1.9), (34, 21, 1.7), (26, 25, 1.5)):
        p.ell(cx - r, cy - r, cx + r, cy + r, cut=True)
    p.line(curve((38, 14), (60, 4), (66, 22)), 4)
    p.ell(60, 19, 72, 31)
    p.line([(62, 27), (70, 27)], 0.8, cut=True)
    p.line(curve((38, 22), (50, 30), (54, 39)), 2.2)


def beta_tank(p):
    legs(p, (16, 22, 28, 34, 40, 46), 28, foot=39, w=1.5, spread=2.5)
    p.ell(10, 14, 58, 34)
    p.ell(46, 10, 72, 34)
    p.ell(54, 15, 70, 30, cut=True)
    for i in range(9):
        a = 2 * np.pi * i / 9
        cx, cy = 62 + 6.2 * np.cos(a), 22.5 + 6.2 * np.sin(a)
        p.poly([(cx + 1.3 * np.sin(a), cy - 1.3 * np.cos(a)), (cx - 1.3 * np.sin(a), cy + 1.3 * np.cos(a)),
                (62 + 3.4 * np.cos(a), 22.5 + 3.4 * np.sin(a))], cut=True, erase=True)
    p.line(curve((16, 22), (30, 16), (46, 20)), 0.6, cut=True)


def beta_grappler(p):
    legs(p, (12, 20, 28), 30, w=2.2, spread=2)
    p.ell(4, 12, 40, 36)
    p.line(curve((32, 20), (44, 6), (52, 10)), 4.6)
    p.poly([(48, 6), (64, 1), (74, 6), (66, 9), (56, 10)])
    p.poly([(50, 12), (64, 13), (72, 18), (60, 18)])
    p.line(curve((34, 28), (46, 30), (52, 26)), 3.6)
    p.poly([(49, 23), (62, 21), (69, 26), (60, 28)])
    p.poly([(50, 28), (60, 30), (65, 34), (55, 33)])
    for y in (18, 24, 30):
        p.line(curve((8, y), (20, y - 3), (34, y)), 0.6, cut=True)


def beta_destroyer(p):
    legs(p, (12, 19, 26, 33, 40), 30, foot=40, w=1.6, spread=2.5)
    p.ell(6, 12, 46, 34)
    p.poly([(36, 4), (52, 2), (66, 10), (72, 22), (68, 34), (54, 38), (44, 30), (40, 18)])
    for k in (0.75, 0.5):
        cx, cy = 56, 20
        pts = [(36, 4), (52, 2), (66, 10), (72, 22), (68, 34), (54, 38), (44, 30), (40, 18), (36, 4)]
        p.line([(cx + (x - cx) * k, cy + (y - cy) * k) for x, y in pts], 0.6, cut=True, cap=False)
    p.line([(12, 22), (40, 20)], 0.6, cut=True)


def beta_fort(p):
    for i, x in enumerate((3, 10, 17, 24, 52, 59, 66, 73)):
        top = (30 if x < 38 else 46, 10)
        p.line(curve(top, ((top[0] + x) / 2, 8 + abs(x - 38) / 6), (x, 41)), 1.3)
    p.ell(22, 3, 52, 16)
    p.ell(26, 5, 34, 11, cut=True)
    p.line(curve((48, 10), (66, 6), (64, 24)), 2.6)
    p.line(curve((64, 24), (62, 30), (56, 32)), 1.8)
    p.poly([(56, 30), (52, 35), (58, 33.5)])
    p.line(curve((26, 12), (38, 14), (50, 10)), 0.6, cut=True)


def beta_heavy_laser(p):
    legs(p, (14, 22, 30, 38, 46, 54), 30, foot=41, w=1.3, spread=3)
    p.ell(8, 10, 62, 36)
    p.ell(28, 0, 60, 26)
    p.ring(32, 3.5, 56, 22.5, 1.2)
    p.ell(39, 8, 49, 18, cut=True)
    p.line(curve((12, 26), (34, 34), (58, 26)), 0.6, cut=True)


def beta_hive(p):  # A-target: hive monument
    p.ell(2, 31, 74, 52)
    p.poly([(29, 34), (34, 12), (38, 0), (42, 12), (47, 34)])
    for x, h in ((18, 22), (58, 20), (10, 28), (66, 27)):
        p.poly([(x - 4, 36), (x - 0.5, h), (x + 0.5, h), (x + 4, 36)])
    for y in (10, 17, 24, 30):
        w = 4 + (y / 34) * 8
        p.line([(38 - w / 2, y), (38 + w / 2, y + 1)], 0.6, cut=True)
    p.line(curve((6, 37), (38, 33), (70, 37)), 0.6, cut=True)


EMBLEMS = {
    "mbt": mbt, "ifv": ifv, "sp_howitzer": sp_howitzer, "towed_gun": towed_gun, "mlrs": mlrs,
    "rocket_truck": rocket_truck, "attack_heli": attack_heli, "scout_heli": scout_heli, "uav": uav,
    "dagger_wings": dagger_wings, "tsf_bust": tsf_bust, "tsf_crossed_blades": tsf_crossed_blades,
    "royal_guard": royal_guard, "asa": asa, "landing_craft": landing_craft, "tsa": tsa,
    "tsa_carrier": tsa_carrier, "xg70": xg70, "beta_soldier": beta_soldier, "beta_warrior": beta_warrior,
    "beta_tank": beta_tank, "beta_grappler": beta_grappler, "beta_destroyer": beta_destroyer,
    "beta_fort": beta_fort, "beta_heavy_laser": beta_heavy_laser, "beta_hive": beta_hive,
}


def _bbox(fn):
    p = Pen(DW + 40, DH + 40, ox=20, oy=20)
    fn(p)
    b, _ = p.masks()
    ys, xs = np.nonzero(b > 0.05)
    return xs.min() - 20, ys.min() - 20, xs.max() + 1 - 20, ys.max() + 1 - 20


def render(name, colour, W=DW, H=DH, pad=1.0):
    """Render emblem `name` fitted into a WxH tile, returns RGBA Image."""
    fn = EMBLEMS[name]
    x0, y0, x1, y1 = _bbox(fn)
    k = min((W - 2 * pad) / (x1 - x0), (H - 2 * pad) / (y1 - y0))
    if W >= DW:
        k = min(k, 1.0)
    ox = (W - (x1 - x0) * k) / 2 - x0 * k
    oy = (H - (y1 - y0) * k) / 2 - y0 * k
    small = H < 20
    p = Pen(W, H, k, ox, oy, min_px=0.9 if small else 0.0)
    fn(p)
    body, cut = p.masks()
    if small:  # panel lines vanish at map scale
        cut = cut * 0.5
    yy = np.linspace(0, 1, H)[:, None] * np.ones((1, W))
    shade = 1.0 - 0.38 * yy
    m = (body > 0.5).astype(np.float32)
    top = np.clip(m - np.vstack([np.zeros((1, W)), m[:-1]]), 0, 1)
    rgb = np.asarray(colour, np.float32)[None, None, :] * (0.62 + 0.45 * shade)[..., None]
    rgb = rgb * (1 - 0.8 * cut[..., None]) + INK * 0.8 * cut[..., None]
    rgb = rgb + top[..., None] * 38
    grown = np.asarray(Image.fromarray((body > 0.35).astype(np.uint8) * 255).filter(ImageFilter.MaxFilter(3))).astype(np.float32) / 255
    edge = (grown > 0) & (body < 0.5)
    rgb[edge] = INK
    alpha = np.maximum(body, grown * 0.85) * 255
    return Image.fromarray(np.dstack([np.clip(rgb, 0, 255), alpha]).astype(np.uint8), "RGBA")
