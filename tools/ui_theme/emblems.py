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
        self.tone = Image.new("L", (W * SS, H * SS), 200)
        self.db, self.dc, self.dt = ImageDraw.Draw(self.body), ImageDraw.Draw(self.cut), ImageDraw.Draw(self.tone)
        self.t, self.seam = 200, False

    def set(self, tone=None, seam=None):
        """tone 0..1 (part brightness) and whether new parts get a seam line around them"""
        if tone is not None:
            self.t = int(tone * 255)
        if seam is not None:
            self.seam = seam

    def _p(self, pts):
        return [((x * self.k + self.ox) * SS, (y * self.k + self.oy) * SS) for x, y in pts]

    def _d(self, cut, erase=False):
        if cut:
            return self.dc, 0 if erase else 255
        return self.db, 0 if erase else 255

    def poly(self, pts, cut=False, erase=False, seam=None):
        d, f = self._d(cut, erase)
        P = self._p(pts)
        d.polygon(P, fill=f)
        if not cut and not erase:
            self.dt.polygon(P, fill=self.t)
            self.dc.polygon(P, fill=0)
            if self.seam if seam is None else seam:
                self.dc.line(P + [P[0]], fill=255, width=max(1, round(self._w(0.6) * SS)))

    def ell(self, x0, y0, x1, y1, cut=False, erase=False):
        d, f = self._d(cut, erase)
        (a, b), (c, e) = self._p([(x0, y0), (x1, y1)])
        d.ellipse([a, b, c, e], fill=f)
        if not cut and not erase:
            self.dt.ellipse([a, b, c, e], fill=self.t)
            self.dc.ellipse([a, b, c, e], fill=0)
            if self.seam:
                self.dc.ellipse([a, b, c, e], fill=0, outline=255, width=max(1, round(self._w(0.6) * SS)))

    def ring(self, x0, y0, x1, y1, w, cut=True):
        d, f = self._d(cut)
        (a, b), (c, e) = self._p([(x0, y0), (x1, y1)])
        d.ellipse([a, b, c, e], outline=f, width=max(1, round(self._w(w) * SS)))

    def rect(self, x0, y0, x1, y1, r=0, cut=False, erase=False):
        d, f = self._d(cut, erase)
        (a, b), (c, e) = self._p([(x0, y0), (x1, y1)])
        d.rounded_rectangle([a, b, c, e], radius=r * self.k * SS, fill=f)
        if not cut and not erase:
            self.dt.rounded_rectangle([a, b, c, e], radius=r * self.k * SS, fill=self.t)
            self.dc.rounded_rectangle([a, b, c, e], radius=r * self.k * SS, fill=0)

    def _w(self, w):
        return max(w * self.k, self.min_px)

    def line(self, pts, w, cut=False, erase=False, cap=True):
        d, f = self._d(cut, erase)
        P = self._p(pts)
        ww = self._w(w) * SS
        ds = [(d, f)] + ([(self.dt, self.t), (self.dc, 0)] if not cut and not erase else [])
        for dd, ff in ds:
            dd.line(P, fill=ff, width=max(1, round(ww)), joint="curve")
            if cap:
                for x, y in (P[0], P[-1]):
                    dd.ellipse([x - ww / 2, y - ww / 2, x + ww / 2, y + ww / 2], fill=ff)

    def masks(self):
        b = np.asarray(self.body.resize((self.W, self.H), Image.LANCZOS)).astype(np.float32) / 255
        c = np.asarray(self.cut.resize((self.W, self.H), Image.LANCZOS)).astype(np.float32) / 255
        return np.clip(b, 0, 1), np.clip(c, 0, 1) * np.clip(b, 0, 1)

    def lighting(self, soft=1.1):
        """volume shading from the silhouette (emboss lit from the top left) times part tone"""
        hb = self.body.filter(ImageFilter.GaussianBlur(float(soft * SS * max(self.k, 0.5))))
        h = np.asarray(hb).astype(np.float32) / 255
        gy, gx = np.gradient(h)
        lam = np.clip(0.5 - (gx * -0.55 + gy * -0.83) * SS * 2.2, 0, 1)
        lam = np.where(np.asarray(self.body) > 0, lam, 0.5)
        t = np.asarray(self.tone).astype(np.float32) / 255
        out = Image.fromarray((np.clip(lam, 0, 1) * 255).astype(np.uint8)).resize((self.W, self.H), Image.LANCZOS)
        tt = Image.fromarray((t * 255).astype(np.uint8)).resize((self.W, self.H), Image.BOX)
        return np.asarray(out).astype(np.float32) / 255, np.asarray(tt).astype(np.float32) / 255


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

def waves(p, y=34, amp=1.6, n=4, x0=2, x1=74, thick=3.2):
    pts = [(x, y + amp * np.sin((x - x0) / (x1 - x0) * n * 2 * np.pi)) for x in np.linspace(x0, x1, 60)]
    p.poly(pts + [(x1, y + thick + 4), (x0, y + thick + 4)])
    pts2 = [(x, y + 4.5 + amp * np.sin((x - x0) / (x1 - x0) * n * 2 * np.pi + 1.4)) for x in np.linspace(x0, x1, 60)]
    p.line(pts2, 0.7, cut=True, cap=False)




# ---------------------------------------------------------------- TSF figures (v2)
# A standing TSF in three-quarter profile facing right, ~40 units tall. Parts are drawn
# back to front with tones (far side darker) and seams so the armour plates read.

def _shift(pts, dx=0, dy=0):
    return [(x + dx, y + dy) for x, y in pts]


def tsf_figure(p, x=0, y=0, jump=True, head=True, far_arm=True, near_arm="low", stance=0):
    S = lambda pts: _shift(pts, x, y)
    p.set(seam=True)
    # far leg
    p.set(tone=0.45)
    p.poly(S([(29 - stance, 20), (34 - stance, 20), (33 - stance, 29), (29 - stance, 29)]))
    p.poly(S([(28 - stance * 1.6, 29), (33 - stance * 1.4, 29), (32 - stance * 1.8, 38.5), (27 - stance * 2, 38.5)]))
    p.poly(S([(24 - stance * 2, 38.5), (33 - stance * 1.8, 38.5), (33 - stance * 1.8, 41), (23 - stance * 2, 41)]))
    if jump:  # hip jump units
        p.set(tone=0.6)
        p.poly(S([(31, 14), (22, 24.5), (19, 24), (18.5, 21), (28, 12)]))
        p.poly(S([(22, 24.5), (19.5, 28), (16.5, 26.5), (19, 24)]))
        p.line(S([(27.5, 15), (21, 22.5)]), 0.45, cut=True)
    if far_arm:
        p.set(tone=0.42)
        p.poly(S([(28, 7.5), (33, 7.5), (33, 12.5), (28, 12.5)]))
        p.poly(S([(29, 12), (32, 12), (31.5, 19), (28.5, 19)]))
    # torso
    p.set(tone=0.95)
    p.poly(S([(31, 7), (40, 6.5), (42.5, 11.5), (40.5, 17.5), (32, 17.5), (30, 12)]))
    p.set(tone=0.7)
    p.poly(S([(32.5, 17.5), (40, 17.5), (39, 21.5), (33.5, 21.5)]))
    # near leg
    p.set(tone=0.85)
    p.poly(S([(34.5 + stance, 21), (40.5 + stance, 21), (40.5 + stance, 29.5), (35.5 + stance, 30.5)]))
    p.poly(S([(36.5 + stance * 1.4, 30), (41.5 + stance * 1.4, 30), (42.5 + stance * 1.6, 38.5), (36.5 + stance * 1.6, 38.5)]))
    p.set(tone=1.0)
    p.poly(S([(38.5 + stance * 1.3, 27.5), (43 + stance * 1.3, 28.5), (42 + stance * 1.4, 33), (38 + stance * 1.3, 32)]))
    p.set(tone=0.8)
    p.poly(S([(35.5 + stance * 1.6, 38.5), (45.5 + stance * 1.6, 38.5), (46.5 + stance * 1.6, 41), (34.5 + stance * 1.6, 41)]))
    if head:
        p.set(tone=1.0)
        p.poly(S([(33.5, 1.8), (39, 1.8), (40.5, 4.5), (38.5, 7), (34.5, 7), (33, 4.5)]))
        p.line(S([(35.5, 2), (32, -0.5)]), 0.55)
        p.line(S([(36, 4.2), (40.2, 4.2)]), 0.7, cut=True)
    # near shoulder block
    p.set(tone=1.0)
    p.poly(S([(36.5, 6.5), (44.5, 5.5), (46, 12.5), (39, 14)]))
    p.line(S([(38, 9.5), (45, 8.6)]), 0.45, cut=True)
    p.set(tone=0.9)
    if near_arm == "low":
        p.poly(S([(39, 13), (42.5, 13), (42, 19.5), (38.5, 19.5)]))
        p.poly(S([(38.5, 19), (42.5, 19), (42, 25), (39, 25)]))
    p.set(seam=False)
    return S


def _rifle(p, S, tone=0.75):
    p.set(tone=tone, seam=True)
    p.poly(S([(38, 16.5), (40, 13.5), (52, 12.5), (52, 15.8), (43, 17.6)]))
    p.poly(S([(52, 13.3), (66, 12.6), (66, 14.4), (52, 15)]))
    p.poly(S([(44, 16.8), (47, 16.4), (46.5, 21), (43.8, 21)]))
    p.set(tone=0.9)
    p.poly(S([(39, 13), (42.5, 12.5), (45.5, 16.5), (42, 18)]))
    p.set(seam=False)


def tsf_rifle(p):  # (not used for the kept battalion icon; handy base)
    S = tsf_figure(p, near_arm=None)
    _rifle(p, S)


def tsf_support(p):  # TSF behind a tall multipurpose shield, container on the back
    p.set(tone=0.55, seam=True)
    p.rect(17, 7, 28, 25, r=1)
    p.line([(18.5, 13), (26.5, 13)], 0.45, cut=True)
    p.line([(18.5, 19), (26.5, 19)], 0.45, cut=True)
    S = tsf_figure(p, x=-2, jump=False, near_arm=None)
    p.set(tone=0.85, seam=True)
    p.poly([(41, 5), (50, 6.5), (51, 33), (47, 37), (42, 36), (41.5, 20)])
    p.poly([(50, 6.5), (53, 8.5), (53.5, 31), (51, 33)])
    p.set(tone=0.95)
    p.poly([(38, 13), (42, 12.5), (44, 17), (40, 18.5)])
    p.line([(43, 10), (49.5, 10.8)], 0.45, cut=True)
    p.line([(43, 30), (49.5, 30.5)], 0.45, cut=True)
    p.rect(44, 18, 48, 24, cut=True)
    p.set(seam=False)


def tsf_blade(p):  # special forces: lunging TSF, long blade forward, second on the back
    p.set(tone=0.5, seam=True)
    p.poly([(22, 18), (13, 2), (15, 1), (25, 16)])
    S = tsf_figure(p, x=-6, stance=3, near_arm=None)
    p.set(tone=0.9, seam=True)
    p.poly([(33, 12), (37, 11.5), (41, 9), (43, 11.5), (38, 15), (34, 16)])
    p.set(tone=1.0)
    p.poly([(41, 10.5), (72, 1.5), (74, 1.8), (43, 12.3)])
    p.set(tone=0.7)
    p.poly([(39, 9.6), (41.2, 8.4), (44, 13.2), (41.8, 14.2)])
    p.line([(46, 9.6), (70, 2.5)], 0.35, cut=True)
    p.set(seam=False)


def royal_guard(p):  # Imperial Royal Guard TSF: forward crest blade, katana held low
    S = tsf_figure(p, x=-2, near_arm=None)
    p.set(tone=1.0, seam=True)
    p.poly([(36, 2.5), (40, 0.2), (49, -1.5), (41, 2), (38, 3.5)])
    p.set(tone=0.9)
    p.poly([(37, 13), (40.5, 12.5), (43, 19), (39.5, 20)])
    p.poly([(39.5, 19), (43, 19), (45.5, 24), (42.5, 25)])
    p.set(tone=1.0)
    p.poly([(44, 23), (46, 24.5), (66, 38.5), (68, 40), (65, 39), (44.5, 25.5)])
    p.set(tone=0.6)
    p.poly([(41.5, 21.6), (44.2, 20.8), (46.4, 25.4), (44, 26.4)])
    p.set(seam=False)


def tsa(p):  # heavy tactical surface attacker: hunched, twin shoulder gun pods
    p.set(seam=True)
    p.set(tone=0.45)
    p.poly([(25, 22), (31, 22), (30, 31), (25, 31)])
    p.poly([(22, 31), (29, 31), (29, 38.5), (21, 38.5)])
    p.poly([(18, 38.5), (30, 38.5), (30, 41), (17, 41)])
    p.set(tone=0.55)
    p.rect(14, 8, 28, 22, r=2)
    p.set(tone=0.95)
    p.poly([(22, 9), (38, 6), (46, 10), (47, 19), (40, 24), (24, 24), (20, 16)])
    p.line([(24, 15), (44, 13)], 0.45, cut=True)
    p.set(tone=0.8)
    p.poly([(32, 23), (40, 23), (41, 31), (34, 32)])
    p.poly([(34, 31), (41, 31), (43, 38.5), (34, 38.5)])
    p.set(tone=1.0)
    p.poly([(37, 27.5), (42.5, 28.5), (42, 33), (37, 32)])
    p.set(tone=0.8)
    p.poly([(32, 38.5), (46, 38.5), (47, 41), (31, 41)])
    for yy, tt in ((7, 0.7), (14, 1.0)):
        p.set(tone=tt)
        p.rect(36, yy, 54, yy + 5.5, r=2.5)
        p.line([(40, yy + 2.75), (52, yy + 2.75)], 0.4, cut=True)
        p.set(tone=tt * 0.85)
        for k in (1.4, 2.75, 4.1):
            p.line([(54, yy + k), (68, yy + k)], 0.85, cut=False)
    p.set(tone=0.9)
    p.ell(32, 7, 38, 12)
    p.line([(33.5, 9.5), (37.5, 9.5)], 0.6, cut=True)
    p.set(seam=False)


def tsa_carrier(p):  # TSA support: same frame, cargo container instead of guns
    p.set(seam=True)
    p.set(tone=0.45)
    p.poly([(25, 22), (31, 22), (30, 31), (25, 31)])
    p.poly([(22, 31), (29, 31), (29, 38.5), (21, 38.5)])
    p.poly([(18, 38.5), (30, 38.5), (30, 41), (17, 41)])
    p.set(tone=0.7)
    p.rect(6, 2, 32, 17, r=1)
    for xx in (12.5, 19, 25.5):
        p.line([(xx, 3.5), (xx, 15.5)], 0.45, cut=True)
    p.set(tone=0.95)
    p.poly([(22, 12), (38, 9), (46, 13), (47, 21), (40, 25), (24, 25), (20, 18)])
    p.set(tone=0.8)
    p.poly([(32, 24), (40, 24), (41, 31), (34, 32)])
    p.poly([(34, 31), (41, 31), (43, 38.5), (34, 38.5)])
    p.set(tone=1.0)
    p.poly([(37, 27.5), (42.5, 28.5), (42, 33), (37, 32)])
    p.set(tone=0.8)
    p.poly([(32, 38.5), (46, 38.5), (47, 41), (31, 41)])
    p.poly([(42, 15), (48, 14), (52, 22), (48, 24)])
    p.set(tone=0.9)
    p.ell(33, 10, 39, 15)
    p.line([(34.5, 12.5), (38.5, 12.5)], 0.6, cut=True)
    p.set(seam=False)


def asa(p):  # amphibious attacker: headless hull, arm gun pods, wading
    p.set(seam=True)
    p.set(tone=0.5)
    p.poly([(26, 24), (32, 24), (31, 33), (26, 33)])
    p.set(tone=0.95)
    p.poly([(14, 14), (24, 6), (40, 4), (52, 9), (54, 17), (46, 24), (24, 26), (15, 22)])
    p.line([(20, 13), (50, 11)], 0.45, cut=True)
    p.line([(36, 5), (34, 25)], 0.45, cut=True)
    p.set(tone=0.7)
    p.poly([(44, 9), (51, 10), (51, 13.5), (45, 13)])
    p.set(tone=0.85)
    p.poly([(36, 24), (43, 24), (44, 34), (37, 34)])
    p.set(tone=1.0)
    p.rect(42, 15, 62, 21, r=2.5)
    p.line([(62, 17), (72, 17)], 1.0)
    p.line([(62, 19), (70, 19)], 1.0)
    p.set(tone=0.6)
    p.rect(10, 17, 26, 22, r=2.2)
    p.set(seam=False)
    p.set(tone=0.55)
    waves(p, 32)


def landing_craft(p):  # ASA support: amphibious transport
    p.set(seam=True, tone=0.95)
    p.poly([(5, 18), (60, 18), (71, 24), (66, 32), (9, 32)])
    p.set(tone=0.75)
    p.poly([(9, 18), (11, 9), (25, 9), (27, 18)])
    p.rect(16.5, 3, 18.5, 9)
    p.line([(12, 12.5), (24, 12.5)], 0.9, cut=True)
    p.set(tone=0.6)
    for xx in (31, 44):
        p.rect(xx, 10, xx + 11, 18)
        p.line([(xx + 5.5, 11), (xx + 5.5, 17)], 0.4, cut=True)
    p.set(seam=False)
    p.line([(9, 24.5), (66, 24.5)], 0.45, cut=True)
    p.set(tone=0.55)
    waves(p, 31)


def xg70(p):  # strategic mobile fortress: wedge hull, deck tower, bow cannon, forearms
    p.set(seam=True)
    p.set(tone=0.55)
    p.rect(8, 22, 34, 31, r=2)
    p.rect(38, 20, 64, 29, r=2)
    p.set(tone=0.95)
    p.poly([(1, 19), (8, 12), (28, 9), (58, 10), (70, 13), (73, 17), (70, 20), (60, 23), (30, 26), (5, 25)])
    p.set(tone=1.0)
    p.poly([(16, 9.5), (22, 3.5), (42, 2.5), (50, 6), (52, 10)])
    p.set(tone=0.75)
    p.poly([(62, 14.5), (76, 15.5), (76, 18), (63, 19)])
    p.set(seam=False)
    for xx in (12, 18, 24, 42, 48, 54):
        p.line([(xx, 27), (xx + 4, 27)], 0.6, cut=True)
    p.line([(4, 18.5), (70, 16.5)], 0.45, cut=True)
    for xx in (22, 36, 50):
        p.line([(xx, 10), (xx - 2, 25)], 0.45, cut=True)
    for xx in (26, 32, 38, 44):
        p.rect(xx, 5.5, xx + 3, 7.5, cut=True)
    p.ell(56, 12.5, 61, 17.5, cut=True)


# ---------------------------------------------------------------- BETA (v2)

def jleg(p, hip, knee, foot, w, toe=1.5):
    p.line([hip, knee, foot], w)
    p.line([foot, (foot[0] + toe, foot[1])], w * 0.7)


def teeth(p, a, b, n, length, up=True, w=None):
    """light teeth along segment a-b, pointing up or down from it"""
    w = w or ((b[0] - a[0]) / n) * 0.55
    for i in range(n):
        t = (i + 0.5) / n
        x, y = a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t
        d = -length if up else length
        p.poly([(x - w / 2, y), (x + w / 2, y), (x + w * 0.3, y + d), (x - w * 0.3, y + d)])


def beta_soldier(p):  # hunched biped, huge toothed head-mass, long clawed arms
    p.set(tone=0.45)
    jleg(p, (24, 27), (20, 33), (23, 40.5), 3.2)
    p.set(tone=0.7)
    jleg(p, (31, 28), (36, 33), (33, 40.5), 3.4)
    p.set(tone=0.8)
    p.ell(14, 11, 40, 32)
    p.set(tone=1.0)
    p.ell(28, 2, 64, 27)
    p.poly([(46, 15), (63, 12), (65, 19), (48, 23)], cut=True)
    p.set(tone=1.0)
    teeth(p, (47.5, 15.3), (62.5, 12.5), 6, 2.2, up=False)
    teeth(p, (48.5, 22.6), (64, 18.8), 6, 2.0, up=True)
    p.set(tone=0.75)
    p.line([(40, 21), (49, 29), (55, 38)], 2.7)
    for dx, dy in ((4, 2.5), (2, 3.5), (-1, 3.5)):
        p.line([(55, 38), (55 + dx, 38 + dy)], 0.9)
    p.line(curve((18, 20), (26, 27), (36, 28)), 0.45, cut=True)
    p.line(curve((32, 9), (38, 6), (46, 5)), 0.45, cut=True)


def beta_warrior(p):  # biped with domed, pocked head sack and a forward proboscis arm
    p.set(tone=0.45)
    jleg(p, (22, 26), (18, 33), (21, 40.5), 2.2)
    p.set(tone=0.7)
    jleg(p, (30, 26), (35, 33), (32, 40.5), 2.4)
    p.set(tone=0.8)
    p.ell(16, 16, 40, 30)
    p.set(tone=1.0)
    p.ell(6, 1, 42, 24)
    for y0 in (6, 11, 16):
        p.line(curve((9, y0 + 3), (24, y0 - 3), (40, y0 + 2)), 0.45, cut=True)
    for cx, cy in ((16, 8), (30, 13), (22, 18)):
        p.ell(cx - 0.8, cy - 0.8, cx + 0.8, cy + 0.8, cut=True)
    p.set(tone=0.85)
    p.line(curve((38, 16), (54, 6), (62, 18)), 3.4)
    p.line(curve((62, 18), (66, 26), (64, 31)), 2.6)
    for dx, dy in ((3, 3), (0, 4), (-3, 3)):
        p.line([(64, 31), (64 + dx, 31 + dy)], 0.9)
    p.set(tone=0.7)
    p.line(curve((38, 24), (46, 30), (48, 37)), 1.8)
    p.line([(48, 37), (51, 39)], 0.9)
    p.ell(36, 18, 39, 21, cut=True)


def beta_tank(p):  # small hexapod: round body, gaping toothed maw in front
    p.set(tone=0.5)
    for x in (14, 24, 34):
        jleg(p, (x, 28), (x - 4, 32), (x - 2, 40.5), 1.6, toe=-1.2)
    p.set(tone=0.75)
    for x in (20, 30, 40):
        jleg(p, (x, 29), (x + 4, 33), (x + 2.5, 40.5), 1.7)
    p.set(tone=0.9)
    p.ell(8, 10, 54, 34)
    p.set(tone=1.0)
    p.ell(42, 6, 72, 34)
    p.ell(50, 12, 70, 30, cut=True)
    p.set(tone=1.0)
    for i in range(11):
        a = 2 * np.pi * i / 11
        cx, cy = 60 + 9.6 * np.cos(a), 21 + 8.6 * np.sin(a)
        ix, iy = 60 + 5.2 * np.cos(a), 21 + 4.6 * np.sin(a)
        nx, ny = -np.sin(a) * 1.3, np.cos(a) * 1.2
        p.poly([(cx + nx, cy + ny), (cx - nx, cy - ny), (ix, iy)])
    p.ell(44, 8, 47, 11, cut=True)
    p.line(curve((12, 20), (28, 13), (44, 16)), 0.45, cut=True)
    p.line(curve((12, 26), (28, 22), (44, 26)), 0.45, cut=True)


def beta_grappler(p):  # big quadruped body, two huge pincer forearms
    p.set(tone=0.45)
    for x in (12, 26):
        jleg(p, (x, 28), (x - 4, 33), (x - 2, 40.5), 2.6, toe=-1.5)
    p.set(tone=0.85)
    p.ell(4, 6, 44, 34)
    for y in (12, 18, 24):
        p.line(curve((8, y + 4), (24, y - 2), (42, y + 2)), 0.45, cut=True)
    p.set(tone=0.7)
    for x in (18, 32):
        jleg(p, (x, 30), (x + 4, 34), (x + 2, 40.5), 2.8)
    p.set(tone=0.75)
    p.line(curve((36, 26), (46, 31), (52, 26)), 4.2)
    p.poly([(49, 22), (63, 20), (71, 25), (62, 27), (55, 29)])
    p.poly([(52, 27), (62, 28.5), (68, 33), (58, 32)])
    p.set(tone=1.0)
    p.line(curve((34, 14), (44, 4), (52, 9)), 4.8)
    p.poly([(48, 4), (62, 0.5), (73, 5), (64, 8), (55, 9.5)])
    p.poly([(51, 10), (62, 11), (71, 15.5), (59, 16)])
    p.ell(40, 18, 43, 21, cut=True)


def beta_destroyer(p):  # armoured frontal carapace on a hexapod body
    p.set(tone=0.45)
    for x in (10, 20, 30):
        jleg(p, (x, 29), (x - 4, 33), (x - 2, 40.5), 1.9, toe=-1.2)
    p.set(tone=0.75)
    p.ell(4, 12, 46, 35)
    p.line(curve((8, 22), (24, 17), (42, 21)), 0.45, cut=True)
    p.set(tone=0.7)
    for x in (16, 26, 36):
        jleg(p, (x, 30), (x + 4, 34), (x + 2, 40.5), 2.0)
    shell = [(34, 5), (50, 1), (64, 7), (72, 19), (70, 32), (58, 39), (46, 35), (40, 22)]
    p.set(tone=1.0, seam=True)
    p.poly(shell)
    p.set(seam=False)
    cx, cy = 57, 20
    for k, tt in ((0.72, 0.85), (0.44, 0.7)):
        p.set(tone=tt, seam=True)
        p.poly([(cx + (x - cx) * k, cy + (y - cy) * k) for x, y in shell])
    p.set(seam=False)


def beta_fort(p):  # towering decapod with a long stinger tail
    p.set(tone=0.5)
    for x in (6, 16, 58, 68):
        top = (31 if x < 38 else 45, 10)
        p.line(curve(top, ((top[0] + x) / 2, 9 + abs(x - 38) / 7), (x, 41)), 1.1)
    p.set(tone=0.75)
    for x in (1, 11, 22, 54, 64, 74):
        top = (30 if x < 38 else 46, 11)
        p.line(curve(top, ((top[0] + x) / 2, 7 + abs(x - 38) / 7), (x, 41)), 1.4)
    p.set(tone=1.0)
    p.ell(20, 2, 54, 17)
    p.line(curve((22, 11), (37, 15), (52, 11)), 0.45, cut=True)
    p.ell(25, 5, 30, 9, cut=True)
    p.set(tone=0.9)
    p.line(curve((50, 8), (68, 3), (66, 22)), 2.6)
    p.line(curve((66, 22), (64, 30), (56, 32)), 1.8)
    p.poly([(57, 30), (51, 35.5), (58, 33.5)])
    p.set(tone=0.7)
    p.line([(37, 16), (37, 27)], 1.2)
    p.ell(35, 26, 39, 30)


def beta_heavy_laser(p):  # bulky ovoid body crowned by a huge lens eye, short legs
    p.set(tone=0.45)
    for x in (12, 22, 32):
        jleg(p, (x, 30), (x - 4, 34), (x - 2, 40.5), 1.7, toe=-1.2)
    p.set(tone=0.75)
    for x in (40, 50, 58):
        jleg(p, (x, 30), (x + 4, 34), (x + 2, 40.5), 1.8)
    p.set(tone=0.85)
    p.ell(6, 12, 64, 36)
    p.line(curve((10, 26), (34, 33), (60, 26)), 0.45, cut=True)
    p.set(tone=1.0)
    p.ell(26, 0, 62, 28)
    p.ell(30.5, 3.5, 57.5, 24.5, cut=True)
    p.set(tone=0.55)
    p.ell(33, 5.5, 55, 22.5)
    p.ell(38.5, 8.5, 49.5, 19.5, cut=True)
    p.line(curve((35, 9), (40, 5.5), (47, 6)), 0.6, cut=True)


def beta_hive(p):  # hive monument: ribbed spire rising from a mound
    p.set(tone=0.7)
    p.ell(2, 31, 74, 52)
    p.line(curve((6, 37), (38, 32), (70, 37)), 0.45, cut=True)
    p.set(tone=0.8)
    for x, h in ((10, 28), (66, 27), (18, 21), (58, 19)):
        p.poly([(x - 3.5, 36), (x - 0.4, h), (x + 0.4, h), (x + 3.5, 36)])
    p.set(tone=1.0)
    p.poly([(29, 35), (33.5, 13), (37.5, 0), (38.5, 0), (42.5, 13), (47, 35)])
    for y in (8, 14, 20, 26, 31):
        w = 2 + (y / 35) * 16
        p.line(curve((38 - w / 2, y), (38, y + 1.6), (38 + w / 2, y)), 0.5, cut=True)


EMBLEMS = {
    "mbt": mbt, "ifv": ifv, "sp_howitzer": sp_howitzer, "towed_gun": towed_gun, "mlrs": mlrs,
    "rocket_truck": rocket_truck, "attack_heli": attack_heli, "scout_heli": scout_heli, "uav": uav,
    "dagger_wings": dagger_wings, "tsf_support": tsf_support, "tsf_blade": tsf_blade, "tsf_rifle": tsf_rifle,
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


OVER = 3  # final pass is drawn at 3x the icon size, then anti-aliased down


def render(name, colour, W=DW, H=DH, pad=1.0, over=OVER):
    """Render emblem `name` fitted into a WxH tile, returns RGBA Image.

    Everything (shape, lighting, panel lines, outline) is drawn at `over` times the target
    size and then downsampled with a Lanczos filter, so edges come out anti-aliased."""
    if over > 1:
        big = _render(name, colour, W * over, H * over, pad * over, small=H < 20, unit=over)
        a = np.asarray(big).astype(np.float32)
        a[..., :3] *= a[..., 3:4] / 255  # premultiply so dark outline does not bleed
        small = Image.fromarray(np.clip(a, 0, 255).astype(np.uint8), "RGBA").resize((W, H), Image.LANCZOS)
        s = np.asarray(small).astype(np.float32)
        s[..., :3] /= np.maximum(s[..., 3:4], 1) / 255
        return Image.fromarray(np.clip(s, 0, 255).astype(np.uint8), "RGBA")
    return _render(name, colour, W, H, pad, small=H < 20, unit=1)


def _render(name, colour, W, H, pad, small, unit):
    fn = EMBLEMS[name]
    x0, y0, x1, y1 = _bbox(fn)
    k = min((W - 2 * pad) / (x1 - x0), (H - 2 * pad) / (y1 - y0))
    if W >= DW * unit:
        k = min(k, 1.0 * unit)
    ox = (W - (x1 - x0) * k) / 2 - x0 * k
    oy = (H - (y1 - y0) * k) / 2 - y0 * k
    p = Pen(W, H, k, ox, oy, min_px=(0.9 if small else 0.0) * unit)
    fn(p)
    body, cut = p.masks()
    lam, tone = p.lighting()
    if small:  # panel lines vanish at map scale
        cut = cut * 0.45
    yy = np.linspace(0, 1, H)[:, None] * np.ones((1, W))
    f = 0.42 + 0.52 * tone + 0.55 * (lam - 0.5) - 0.12 * yy
    rgb = np.asarray(colour, np.float32)[None, None, :] * f[..., None]
    cut = np.clip(cut * 1.5, 0, 1)
    rgb = rgb * (1 - 0.8 * cut[..., None]) + INK * 0.8 * cut[..., None]
    grown = np.asarray(Image.fromarray((body > 0.35).astype(np.uint8) * 255).filter(ImageFilter.MaxFilter(2 * unit + 1))).astype(np.float32) / 255
    edge = (grown > 0) & (body < 0.5)
    rgb[edge] = INK
    alpha = np.maximum(body, grown * 0.85) * 255
    return Image.fromarray(np.dstack([np.clip(rgb, 0, 255), alpha]).astype(np.uint8), "RGBA")
