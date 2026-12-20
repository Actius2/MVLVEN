"""Painted scenes for MVLVEN: event pictures and super-event pictures. All procedural (Pillow + numpy), in the mod's grey, exhausted palette.

    python tools/art/scenes.py            # write every picture
    python tools/art/scenes.py --sheet p  # also a preview sheet
"""
import math
import os
import sys

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

sys.path.insert(0, os.path.dirname(__file__))
from common import ROOT, fbm, rng, save, add_glow, grade, gradient, paint  # noqa: E402


class Canvas:
    def __init__(self, w, h, seed):
        self.w, self.h, self.seed = w, h, seed
        self.rgb = np.zeros((h, w, 3), np.float32)
        self.r = rng(seed)

    def mask(self):
        m = Image.new("L", (self.w, self.h), 0)
        return m, ImageDraw.Draw(m)

    def sky(self, top, mid, horizon, hz=0.62, clouds=0.35, cloud_col=(60, 60, 62)):
        self.rgb[:] = gradient(self.w, self.h, [(0, top), (hz * 0.6, mid), (hz, horizon), (1, horizon)])
        n = fbm(self.w, self.h, self.seed, cells=(max(8, self.w // 4), max(6, self.w // 8), max(4, self.w // 16), max(3, self.w // 40)))
        yy = np.linspace(0, 1, self.h)[:, None]
        m = np.clip((n - 0.45) * 3, 0, 1) * clouds * np.clip(1 - yy / hz, 0, 1) ** 0.5
        paint(self.rgb, m, cloud_col)

    def ground(self, y, col, col2=None, rough=0.08):
        m, d = self.mask()
        pts = [(0, self.h)]
        n = 24
        for i in range(n + 1):
            x = self.w * i / n
            pts.append((x, y * self.h + self.r.normal(0, rough * self.h * 0.15)))
        pts.append((self.w, self.h))
        d.polygon(pts, fill=255)
        g = gradient(self.w, self.h, [(0, col), (1, col2 or col)])
        mm = np.asarray(m, np.float32) / 255
        tex = fbm(self.w, self.h, self.seed + 3, cells=(max(4, self.w // 20), max(3, self.w // 60)))
        self.rgb[:] = self.rgb * (1 - mm[..., None]) + g * (0.8 + 0.4 * tex[..., None]) * mm[..., None]

    def ridge(self, y, amp, col, alpha=1.0, seed=0, blur=0):
        m, d = self.mask()
        r = rng(self.seed + seed)
        pts = [(0, self.h)]
        k = 18
        ys = np.cumsum(r.normal(0, 1, k + 1))
        ys = (ys - ys.min()) / (np.ptp(ys) + 1e-6)
        for i in range(k + 1):
            pts.append((self.w * i / k, (y - ys[i] * amp) * self.h))
        pts.append((self.w, self.h))
        d.polygon(pts, fill=255)
        paint(self.rgb, m, col, alpha, blur)

    def skyline(self, base, hmin, hmax, col, broken=0.5, seed=0, alpha=1.0, lights=0.0):
        m, d = self.mask()
        r = rng(self.seed + seed)
        x = -10
        W, H = self.w, self.h
        lit = []
        while x < W + 10:
            bw = int(r.integers(max(3, W // 40), max(5, W // 12)))
            bh = int(r.uniform(hmin, hmax) * H)
            top = base * H - bh
            if r.random() < broken:
                pts = [(x, base * H)]
                st = int(r.integers(3, 7))
                for i in range(st + 1):
                    pts.append((x + bw * i / st, top + r.integers(0, max(2, bh // 2))))
                pts.append((x + bw, base * H))
                d.polygon(pts, fill=255)
            else:
                d.rectangle([x, top, x + bw, base * H], fill=255)
                if r.random() < 0.3:
                    d.rectangle([x + bw * 0.45, top - bh * 0.3, x + bw * 0.5, top], fill=255)
                for _ in range(int(lights * bw * bh / 300)):
                    lit.append((x + r.uniform(2, bw - 2), r.uniform(top + 3, base * H - 3)))
            x += bw + int(r.integers(-2, 4))
        paint(self.rgb, m, col, alpha)
        for (lx, ly) in lit:
            s = max(1, W // 600)
            self.rgb[int(ly):int(ly) + s, int(lx):int(lx) + s] = (200, 170, 100)

    def hive(self, cx, base, height, col, glowcol=None):
        m, d = self.mask()
        W, H = self.w, self.h
        hw = height * 0.18
        d.polygon([(cx * W - hw * 4.5 * H, base * H), (cx * W - hw * 1.3 * H, (base - height * 0.25) * H),
                   (cx * W - hw * 0.35 * H, (base - height) * H), (cx * W + hw * 0.35 * H, (base - height) * H),
                   (cx * W + hw * 1.3 * H, (base - height * 0.25) * H), (cx * W + hw * 4.5 * H, base * H)], fill=255)
        for i in range(6):
            yy = (base - height * (0.3 + i * 0.11)) * H
            wid = hw * (1.2 - i * 0.15) * H
            d.ellipse([cx * W - wid, yy - 2, cx * W + wid, yy + 3], fill=255)
        paint(self.rgb, m, col)
        if glowcol:
            add_glow(self.rgb, cx * W, (base - height) * H, height * H * 0.6, glowcol, 0.5)

    def tsf(self, cx, base, scale, col, flying=False, facing=1):
        m, d = self.mask()
        s = scale * self.h / 100.0 / 50.0  # scale = height in % of image
        X = lambda x: cx * self.w + x * s * facing  # noqa: E731
        Y = lambda y: base * self.h - y * s  # noqa: E731
        lean = 10 if flying else 0
        poly = lambda pts: d.polygon([(X(x + lean * y / 100), Y(y)) for x, y in pts], fill=255)  # noqa: E731
        poly([(-7, 0), (-4, 22), (-1, 22), (-3, 0)])
        poly([(7, 0) if not flying else (12, 6), (4, 22), (1, 22), (3, 0) if not flying else (8, 6)])
        poly([(-6, 22), (6, 22), (8, 38), (-8, 38)])
        poly([(-13, 34), (-7, 38), (-9, 48), (-15, 44)])
        poly([(13, 34), (7, 38), (9, 48), (15, 44)])
        poly([(-11, 20), (-14, 34), (-12, 35), (-9, 22)])
        poly([(11, 20), (14, 34), (16, 34), (13, 22)])
        poly([(-3, 38), (3, 38), (3, 44), (-3, 44)])
        poly([(-1, 44), (1, 44), (5, 50), (3, 50)])
        # rifle
        poly([(12, 24), (30, 30), (30, 32), (12, 27)])
        # back thrusters
        poly([(-8, 30), (-14, 26), (-16, 34), (-10, 36)])
        paint(self.rgb, m, col)
        if flying:
            add_glow(self.rgb, X(-15 + lean * 0.3), Y(28), 6 * s, (255, 170, 80), 1.0)

    def beta_swarm(self, y0, y1, density, col, seed=0):
        m, d = self.mask()
        r = rng(self.seed + seed)
        W, H = self.w, self.h
        for _ in range(int(density * W)):
            y = r.uniform(y0, y1)
            sz = (0.3 + 1.6 * (y - y0) / max(1e-6, (y1 - y0))) * H / 260
            x = r.uniform(0, W)
            d.ellipse([x - 3 * sz, y * H - 2 * sz, x + 3 * sz, y * H + 1.2 * sz], fill=255)
            if r.random() < 0.08:
                d.polygon([(x - 7 * sz, y * H), (x - 4 * sz, y * H - 6 * sz), (x + 5 * sz, y * H - 5 * sz), (x + 8 * sz, y * H)], fill=255)
        paint(self.rgb, m, col)

    def beam(self, x0, y0, x1, y1, col=(255, 200, 220), width=0.004):
        m, d = self.mask()
        d.line([(x0 * self.w, y0 * self.h), (x1 * self.w, y1 * self.h)], fill=255, width=max(1, int(width * self.h)))
        g = m.filter(ImageFilter.GaussianBlur(max(2, self.h * 0.012)))
        paint(self.rgb, np.asarray(g, np.float32) / 255 * 1.6, col, 0.8)
        paint(self.rgb, m, (255, 245, 250))

    def fire(self, x, y, size, smoke=True):
        if smoke:
            m, d = self.mask()
            r = rng(int(x * 1000 + y * 77) + self.seed)
            for i in range(30):
                t = i / 30
                cx = x * self.w + math.sin(t * 4 + r.random()) * size * self.h * 0.6 * t + t * size * self.h
                cy = y * self.h - size * self.h * 3 * t
                rad = size * self.h * (0.2 + 0.9 * t)
                d.ellipse([cx - rad, cy - rad * 0.8, cx + rad, cy + rad * 0.8], fill=int(220 * (1 - t * 0.6)))
            paint(self.rgb, m, (34, 32, 32), 0.75, blur=max(2, int(size * self.h * 0.2)))
        add_glow(self.rgb, x * self.w, y * self.h, size * self.h * 1.6, (255, 120, 40), 0.9)
        add_glow(self.rgb, x * self.w, y * self.h, size * self.h * 0.5, (255, 220, 140), 0.8)

    def sea(self, y, col_far, col_near):
        g = gradient(self.w, self.h, [(0, col_far), (y, col_far), (1, col_near)])
        yy = np.arange(self.h)[:, None]
        m = (yy >= y * self.h).astype(np.float32)
        n = fbm(self.w, self.h, self.seed + 9, cells=(max(3, self.w // 30), max(2, self.w // 90)))
        streak = np.clip((n - 0.6) * 4, 0, 1) * 0.25
        self.rgb[:] = self.rgb * (1 - m[..., None]) + (g * (0.9 + streak[..., None])) * m[..., None]

    def ship(self, cx, y, length, col):
        m, d = self.mask()
        L = length * self.w
        X, Y = cx * self.w, y * self.h
        d.polygon([(X - L / 2, Y), (X + L / 2, Y), (X + L * 0.42, Y + L * 0.06), (X - L * 0.45, Y + L * 0.06)], fill=255)
        d.rectangle([X - L * 0.15, Y - L * 0.08, X + L * 0.1, Y], fill=255)
        d.rectangle([X - L * 0.05, Y - L * 0.16, X, Y - L * 0.08], fill=255)
        d.rectangle([X - L * 0.35, Y - L * 0.03, X - L * 0.22, Y], fill=255)
        paint(self.rgb, m, col)

    def factory(self, base, col, seed=0):
        m, d = self.mask()
        r = rng(self.seed + seed)
        W, H = self.w, self.h
        x = 0
        while x < W:
            bw = r.uniform(0.08, 0.18) * W
            bh = r.uniform(0.08, 0.16) * H
            n = int(r.integers(2, 5))
            pts = [(x, base * H)]
            for i in range(n):
                pts += [(x + bw * i / n, base * H - bh), (x + bw * (i + 1) / n, base * H - bh * 1.35)]
                pts += [(x + bw * (i + 1) / n, base * H - bh)]
            pts.append((x + bw, base * H))
            d.polygon(pts, fill=255)
            if r.random() < 0.6:
                cx = x + bw * r.uniform(0.2, 0.8)
                d.rectangle([cx, base * H - bh * 2.6, cx + W * 0.008, base * H - bh], fill=255)
            x += bw
        paint(self.rgb, m, col)

    def explosion_sphere(self, cx, cy, r, dark=True):
        W, H = self.w, self.h
        yy, xx = np.mgrid[0:H, 0:W]
        d = np.hypot(xx - cx * W, yy - cy * H) / (r * H)
        ring = np.exp(-((d - 1) ** 2) / 0.004)
        core = (d < 1).astype(np.float32)
        if dark:
            paint(self.rgb, core * 0.92, (6, 4, 10))
            paint(self.rgb, np.clip(ring, 0, 1), (200, 160, 255), 0.9)
            add_glow(self.rgb, cx * W, cy * H, r * H * 2.2, (120, 80, 160), 0.5)
        else:
            add_glow(self.rgb, cx * W, cy * H, r * H * 2.0, (255, 220, 160), 1.6)

    def room(self, col_wall, col_table):
        self.rgb[:] = gradient(self.w, self.h, [(0, col_wall), (0.6, tuple(c * 0.8 for c in col_wall)), (1, (20, 20, 22))])
        m, d = self.mask()
        W, H = self.w, self.h
        d.polygon([(W * 0.1, H * 0.95), (W * 0.9, H * 0.95), (W * 0.7, H * 0.62), (W * 0.3, H * 0.62)], fill=255)
        paint(self.rgb, m, col_table)
        for i in range(7):
            x = 0.16 + i * 0.113
            m, d = self.mask()
            d.rectangle([x * W, H * 0.12, (x + 0.06) * W, H * 0.42], fill=255)
            paint(self.rgb, m, (70 + 10 * (i % 3), 70, 74), 0.9)
        for i in range(8):
            x = 0.2 + i * 0.085
            m, d = self.mask()
            d.ellipse([x * W - H * 0.03, H * 0.52, x * W + H * 0.03, H * 0.58], fill=255)
            d.rectangle([x * W - H * 0.04, H * 0.57, x * W + H * 0.04, H * 0.66], fill=255)
            paint(self.rgb, m, (18, 18, 20))
        add_glow(self.rgb, W * 0.5, H * 0.05, H * 0.6, (90, 90, 80), 0.6)

    def finish(self, tint=None, grain=None, vignette=0.5):
        grade(self.rgb, self.seed, grain=grain if grain is not None else max(3.0, 7 - self.w / 400), vignette=vignette, tint=tint)
        return Image.fromarray(np.clip(self.rgb, 0, 255).astype(np.uint8), "RGB")


# ------------------------------------------------------------------ scenes

def s_beta_attack(c):
    c.sky((44, 34, 36), (88, 62, 56), (150, 110, 84), hz=0.55, clouds=0.5, cloud_col=(70, 52, 50))
    c.ridge(0.58, 0.08, (70, 58, 56), seed=1)
    c.hive(0.78, 0.6, 0.42, (40, 34, 40), glowcol=(80, 40, 60))
    c.ground(0.6, (80, 66, 58), (46, 38, 36))
    c.beta_swarm(0.6, 0.98, 3.2, (24, 18, 22))
    c.beam(0.2, 0.62, 0.05, 0.0, col=(255, 160, 190))
    c.beam(0.35, 0.64, 0.42, 0.0, col=(255, 160, 190))
    c.fire(0.12, 0.66, 0.05)
    return c.finish(tint=(255, 228, 220))


def s_city_fall(c, landmark=None, warm=(255, 150, 80), fg=0.34):
    c.sky((26, 24, 30), (70, 50, 46), (170, 96, 60), hz=0.6, clouds=0.55, cloud_col=(40, 34, 34))
    c.skyline(0.7, 0.08, 0.22, (40, 36, 38), broken=0.3, seed=2, alpha=0.8)
    if landmark:
        landmark(c)
    c.skyline(0.78, 0.06, fg, (16, 15, 17), broken=0.7, seed=3)
    for x in (0.18, 0.47, 0.83):
        c.fire(x, 0.74, 0.06)
    c.ground(0.78, (30, 26, 26), (14, 12, 12))
    c.beta_swarm(0.79, 0.99, 2.0, (8, 6, 8), seed=5)
    return c.finish(tint=(255, 235, 225))


def lm_tower(c):  # clock tower
    m, d = c.mask()
    W, H = c.w, c.h
    d.rectangle([W * 0.6, H * 0.28, W * 0.64, H * 0.75], fill=255)
    d.polygon([(W * 0.595, H * 0.28), (W * 0.62, H * 0.18), (W * 0.645, H * 0.28)], fill=255)
    d.rectangle([W * 0.3, H * 0.5, W * 0.6, H * 0.75], fill=255)
    for i in range(10):
        d.polygon([(W * (0.3 + i * 0.03), H * 0.5), (W * (0.315 + i * 0.03), H * 0.46), (W * (0.33 + i * 0.03), H * 0.5)], fill=255)
    paint(c.rgb, m, (28, 26, 28))


def lm_pyramids(c):
    m, d = c.mask()
    W, H = c.w, c.h
    for x, s in ((0.62, 0.22), (0.8, 0.16), (0.48, 0.1)):
        d.polygon([(W * (x - s * 0.8), H * 0.74), (W * x, H * (0.74 - s)), (W * (x + s * 0.8), H * 0.74)], fill=255)
    paint(c.rgb, m, (60, 44, 34))


def lm_spire(c):
    m, d = c.mask()
    W, H = c.w, c.h
    d.polygon([(W * 0.64, H * 0.76), (W * 0.66, H * 0.2), (W * 0.675, H * 0.12), (W * 0.69, H * 0.2), (W * 0.71, H * 0.76)], fill=255)
    for i in range(6):
        y = 0.3 + i * 0.07
        d.rectangle([W * 0.64, H * y, W * 0.71, H * (y + 0.012)], fill=255)
    paint(c.rgb, m, (26, 24, 27))


def lm_lattice(c):  # lattice broadcast tower
    m, d = c.mask()
    W, H = c.w, c.h
    d.line([(W * 0.55, H * 0.76), (W * 0.6, H * 0.15), (W * 0.65, H * 0.76)], fill=255, width=max(2, W // 160))
    for i in range(9):
        y = 0.2 + i * 0.065
        f = (y - 0.15) / 0.61
        d.line([(W * (0.6 - 0.05 * f), H * y), (W * (0.6 + 0.05 * f), H * (y + 0.06))], fill=255, width=max(1, W // 300))
        d.line([(W * (0.6 + 0.05 * f), H * y), (W * (0.6 - 0.05 * f), H * (y + 0.06))], fill=255, width=max(1, W // 300))
    d.rectangle([W * 0.585, H * 0.4, W * 0.615, H * 0.43], fill=255)
    paint(c.rgb, m, (26, 24, 27))


def s_redshift(c):
    c.sky((16, 14, 22), (40, 30, 40), (90, 70, 70), hz=0.6, clouds=0.3)
    c.ridge(0.62, 0.12, (36, 34, 40), seed=4)
    for x in (0.2, 0.45, 0.7, 0.9):
        c.explosion_sphere(x, 0.62, 0.06 + 0.03 * (x * 7 % 1), dark=False)
    c.ground(0.66, (30, 28, 32), (16, 14, 16))
    c.sea(0.84, (40, 44, 54), (20, 22, 28))
    return c.finish(tint=(255, 235, 230))


def s_tsf_sortie(c):
    c.sky((30, 36, 46), (70, 82, 96), (120, 130, 138), hz=0.6, clouds=0.4, cloud_col=(56, 62, 70))
    c.ridge(0.66, 0.1, (60, 66, 72), seed=1, alpha=0.8)
    c.skyline(0.74, 0.04, 0.12, (36, 38, 42), broken=0.6, seed=2)
    c.ground(0.74, (50, 50, 48), (26, 26, 26))
    c.tsf(0.32, 0.58, 30, (22, 24, 28), flying=True)
    c.tsf(0.6, 0.4, 20, (30, 32, 36), flying=True)
    c.tsf(0.8, 0.3, 13, (40, 44, 50), flying=True)
    return c.finish(tint=(230, 238, 245))


def s_hangar(c):
    c.rgb[:] = gradient(c.w, c.h, [(0, (30, 32, 34)), (0.7, (52, 54, 54)), (1, (24, 24, 24))])
    m, d = c.mask()
    for i in range(8):
        x = i / 7
        d.line([(x * c.w, 0), (0.5 * c.w + (x - 0.5) * c.w * 0.4, c.h * 0.4)], fill=255, width=max(1, c.w // 120))
    paint(c.rgb, m, (62, 64, 64), 0.8)
    add_glow(c.rgb, c.w * 0.5, c.h * 0.1, c.h * 0.5, (120, 110, 80), 0.6)
    for x, s in ((0.28, 52), (0.72, 52)):
        c.tsf(x, 0.95, s, (18, 19, 22))
    c.tsf(0.5, 0.9, 40, (28, 30, 32))
    m, d = c.mask()
    d.rectangle([0, c.h * 0.95, c.w, c.h], fill=255)
    paint(c.rgb, m, (14, 14, 14))
    return c.finish(tint=(245, 240, 225))


def s_laser_sky(c):
    c.sky((10, 10, 18), (30, 26, 40), (60, 50, 60), hz=0.7, clouds=0.25)
    c.ridge(0.72, 0.06, (24, 22, 28), seed=2)
    c.ground(0.74, (28, 24, 26), (12, 10, 12))
    for i in range(9):
        x0 = 0.1 + i * 0.1
        c.beam(x0, 0.74, x0 + c.r.uniform(-0.2, 0.25), 0.0, col=(255, 140, 180), width=0.003)
    for x in (0.3, 0.62):
        add_glow(c.rgb, x * c.w, 0.18 * c.h, 0.05 * c.h, (255, 220, 160), 1.5)
    return c.finish(tint=(250, 230, 240))


def s_council(c):
    c.room((52, 58, 70), (36, 28, 22))
    m, d = c.mask()
    W, H = c.w, c.h
    d.ellipse([W * 0.42, H * 0.14, W * 0.58, H * 0.36], outline=255, width=max(1, W // 120))
    d.line([(W * 0.42, H * 0.25), (W * 0.58, H * 0.25)], fill=255, width=max(1, W // 200))
    d.line([(W * 0.5, H * 0.14), (W * 0.5, H * 0.36)], fill=255, width=max(1, W // 200))
    paint(c.rgb, m, (170, 180, 190))
    return c.finish(tint=(235, 240, 250))


def s_refugee(c):
    c.sky((60, 64, 70), (110, 112, 112), (150, 146, 136), hz=0.55, clouds=0.5, cloud_col=(90, 92, 94))
    c.sea(0.55, (80, 88, 96), (36, 42, 50))
    c.ship(0.62, 0.55, 0.34, (34, 36, 40))
    m, d = c.mask()
    W, H = c.w, c.h
    for i in range(14):
        x = 0.05 + i * 0.07 + c.r.uniform(-0.01, 0.01)
        d.polygon([(W * x, H * 0.95), (W * (x + 0.03), H * 0.84), (W * (x + 0.06), H * 0.95)], fill=255)
    d.rectangle([0, H * 0.94, W, H], fill=255)
    paint(c.rgb, m, (56, 52, 44))
    return c.finish(tint=(240, 238, 230))


def s_factory(c):
    c.sky((22, 20, 22), (60, 46, 40), (120, 80, 56), hz=0.65, clouds=0.5, cloud_col=(40, 32, 30))
    c.factory(0.8, (22, 20, 22))
    for x in (0.2, 0.55, 0.8):
        add_glow(c.rgb, x * c.w, 0.76 * c.h, 0.12 * c.h, (255, 150, 60), 0.7)
    c.ground(0.8, (30, 26, 24), (14, 12, 12))
    return c.finish(tint=(255, 238, 225))


def s_orbital(c):
    c.rgb[:] = gradient(c.w, c.h, [(0, (2, 2, 6)), (0.5, (6, 8, 16)), (1, (10, 14, 28))])
    r = c.r
    for _ in range(int(c.w * c.h / 900)):
        x, y = int(r.uniform(0, c.w)), int(r.uniform(0, c.h * 0.7))
        c.rgb[y, x] = 120 + r.uniform(0, 120)
    W, H = c.w, c.h
    yy, xx = np.mgrid[0:H, 0:W]
    d = np.hypot(xx - W * 0.5, yy - H * 2.4) / (H * 1.75)
    planet = (d < 1).astype(np.float32)
    atm = np.exp(-((d - 1) ** 2) / 0.0006)
    paint(c.rgb, planet, (20, 30, 46))
    paint(c.rgb, np.clip(atm, 0, 1), (120, 160, 220), 0.8)
    for i, x in enumerate((0.3, 0.45, 0.62)):
        y = 0.25 + i * 0.12
        m, dd = c.mask()
        dd.polygon([(W * x, H * y), (W * (x + 0.03), H * (y - 0.02)), (W * (x + 0.05), H * (y + 0.02)), (W * (x + 0.02), H * (y + 0.04))], fill=255)
        paint(c.rgb, m, (140, 140, 150))
        c.beam(x + 0.02, y + 0.03, x + 0.02 + 0.1, y + 0.03 + 0.3, col=(255, 150, 90), width=0.004)
    return c.finish(tint=(235, 240, 255), vignette=0.3)


def s_gbomb(c):
    c.sky((20, 16, 30), (50, 40, 70), (90, 76, 100), hz=0.62, clouds=0.3)
    c.ridge(0.66, 0.08, (34, 30, 44), seed=3)
    c.hive(0.5, 0.68, 0.3, (24, 20, 30))
    c.explosion_sphere(0.5, 0.52, 0.2)
    c.ground(0.68, (34, 30, 38), (14, 12, 16))
    return c.finish(tint=(240, 230, 255))


def s_ruins(c):
    c.sky((60, 62, 64), (110, 108, 104), (140, 134, 122), hz=0.62, clouds=0.6, cloud_col=(96, 96, 96))
    c.skyline(0.82, 0.12, 0.42, (44, 44, 46), broken=0.85, seed=6)
    c.ground(0.82, (70, 66, 60), (34, 32, 30))
    c.fire(0.7, 0.8, 0.04)
    c.tsf(0.25, 0.96, 34, (26, 28, 30))
    return c.finish(tint=(240, 240, 235))


def s_coast(c):
    c.sky((40, 50, 60), (90, 100, 108), (130, 134, 130), hz=0.5, clouds=0.5, cloud_col=(70, 78, 86))
    c.sea(0.5, (70, 82, 92), (30, 38, 46))
    m, d = c.mask()
    W, H = c.w, c.h
    d.polygon([(0, H), (0, H * 0.62), (W * 0.35, H * 0.66), (W * 0.55, H * 0.82), (W * 0.6, H)], fill=255)
    paint(c.rgb, m, (40, 40, 38))
    for x in (0.08, 0.2, 0.32):
        m, d = c.mask()
        d.rectangle([W * x, H * 0.56, W * (x + 0.06), H * 0.66], fill=255)
        d.rectangle([W * (x + 0.03), H * 0.58, W * (x + 0.1), H * 0.595], fill=255)
        paint(c.rgb, m, (22, 22, 22))
    c.ship(0.78, 0.52, 0.2, (40, 44, 50))
    return c.finish(tint=(235, 240, 245))


EVENT_SCENES = {
    "tsf_sortie": s_tsf_sortie, "hangar": s_hangar, "laser_sky": s_laser_sky, "council": s_council,
    "refugee_fleet": s_refugee, "war_factory": s_factory, "orbital_drop": s_orbital, "g_bomb": s_gbomb,
    "ruined_city": s_ruins, "coastal_guns": s_coast, "hive_front": s_beta_attack,
}

SUPER = {
    "beta_attack": s_beta_attack,
    "london_fall": lambda c: s_city_fall(c, lm_tower),
    "cairo_fall": lambda c: s_city_fall(c, lm_pyramids, fg=0.14),
    "taipei_fall": lambda c: s_city_fall(c, lm_spire),
    "tokyo_fall": lambda c: s_city_fall(c, lm_lattice),
    "north_america_fall": lambda c: s_city_fall(c),
    "central_america_fall": lambda c: s_city_fall(c),
    "south_america_fall": lambda c: s_city_fall(c),
    "redshiftline_fall": s_redshift,
}

def render(fn, w, h, seed, ss=2):
    c = Canvas(w * ss, h * ss, seed)
    img = fn(c)
    return img.resize((w, h), Image.LANCZOS) if ss > 1 else img


def main(argv):
    out = {}
    for i, (k, fn) in enumerate(EVENT_SCENES.items()):
        img = render(fn, 210, 176, 100 + i, ss=3)
        save(img, "gfx/event_pictures/mvlv_ev_%s.dds" % k)
        out["ev_" + k] = img
        news = render(fn, 397, 153, 200 + i, ss=2)
        save(news, "gfx/event_pictures/mvlv_news_ev_%s.dds" % k)
    for i, (k, fn) in enumerate(SUPER.items()):
        img = render(fn, 620, 300, 300 + i, ss=2)
        save(img, "gfx/superevent_pictures/mvlv_%s.dds" % k)
        out["super_" + k] = img
    gfx = ["# Generated by tools/art/scenes.py\nspriteTypes = {\n"]
    for k in EVENT_SCENES:
        gfx.append('\tspriteType = {\n\t\tname = "GFX_mvlv_ev_%s"\n\t\ttexturefile = "gfx/event_pictures/mvlv_ev_%s.dds"\n\t}\n' % (k, k))
        gfx.append('\tspriteType = {\n\t\tname = "GFX_mvlv_news_ev_%s"\n\t\ttexturefile = "gfx/event_pictures/mvlv_news_ev_%s.dds"\n\t}\n' % (k, k))
    gfx.append("}\n")
    open(os.path.join(ROOT, "interface/MVLV_scene_pictures.gfx"), "w", encoding="utf-8").write("".join(gfx))
    if "--sheet" in argv:
        p = argv[argv.index("--sheet") + 1]
        thumbs = [v.resize((int(v.width * 220 / v.height), 220)) for v in out.values()]
        W = 1800
        rows, row, x = [], [], 0
        for t in thumbs:
            if x + t.width > W:
                rows.append(row)
                row, x = [], 0
            row.append(t)
            x += t.width + 6
        rows.append(row)
        sheet = Image.new("RGB", (W, len(rows) * 226), (20, 20, 20))
        for r, row in enumerate(rows):
            x = 0
            for t in row:
                sheet.paste(t, (x, r * 226))
                x += t.width + 6
        sheet.save(p)


if __name__ == "__main__":
    main(sys.argv[1:])
