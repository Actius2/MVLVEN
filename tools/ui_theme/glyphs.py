"""Symbolic unit glyphs: simple icons (anchor, crosshair, shell, claw ...) instead of
pictures of the units. Drawn in the same 76x42 design space as emblems.py and registered
into emblems.EMBLEMS under 'g_*' names, so emblems.render() draws them.
"""
import numpy as np

import emblems
from emblems import curve

C = (38, 21)


def arc(cx, cy, r, a0, a1, n=24):
    a = np.radians(np.linspace(a0, a1, n))
    return [(cx + r * np.cos(t), cy + r * np.sin(t)) for t in a]


def taper(p, pts, w0, w1):
    """filled stroke along pts whose width goes from w0 to w1"""
    P = np.array(pts, float)
    d = np.gradient(P, axis=0)
    n = np.stack([-d[:, 1], d[:, 0]], 1)
    n /= np.linalg.norm(n, axis=1, keepdims=True) + 1e-9
    w = np.linspace(w0, w1, len(P))[:, None] / 2
    left, right = P + n * w, P - n * w
    p.poly([tuple(v) for v in left] + [tuple(v) for v in right[::-1]])


def hexagon(cx, cy, r):
    return [(cx + r * np.cos(np.radians(60 * i + 30)), cy + r * np.sin(np.radians(60 * i + 30))) for i in range(6)]


# ---------------------------------------------------------------- human

def g_shield_plus(p):
    s = [(24, 3), (52, 3), (52, 20), (38, 40), (24, 20)]
    p.poly(s)
    k = 0.8
    p.line([(C[0] + (x - C[0]) * k, 19 + (y - 19) * k) for x, y in s + s[:1]], 0.6, cut=True, cap=False)
    p.rect(35, 9, 41, 30, erase=True)
    p.rect(28, 16.5, 48, 22.5, erase=True)


def g_bolt(p):
    p.poly([(44, 1), (24, 24), (35, 24), (30, 41), (52, 15), (41, 15), (48, 1)])


def g_uav(p):
    p.poly([(38, 22), (56, 39), (38, 33), (20, 39)])
    for r in (9, 16):
        p.line(arc(38, 24, r, 215, 325), 2.6)


def g_anchor(p):
    p.ring(33.5, 1, 42.5, 10, 2.2, cut=False)
    p.line([(38, 10), (38, 37)], 3.2)
    p.line([(28.5, 14), (47.5, 14)], 2.8)
    p.line(curve((21, 25), (38, 47), (55, 25)), 3.2)
    for f in (lambda q: q, emblems.mirror):
        p.poly(f([(18, 23), (25, 21.5), (24.5, 29)]))


def g_waves_plus(p):
    p.rect(35, 1, 41, 21)
    p.rect(28, 8, 48, 14)
    for y in (27, 33, 39):
        p.line([(x, y + 1.6 * np.sin((x - 16) / 44 * 4 * np.pi)) for x in np.linspace(16, 60, 40)], 2.4)


def g_crosshair(p):
    p.ring(19, 2, 57, 40, 2.6, cut=False)
    for a, b in (((38, 0), (38, 14)), ((38, 28), (38, 42)), ((16, 21), (31, 21)), ((45, 21), (60, 21))):
        p.line([a, b], 2.4, cap=False)
    p.ell(35.5, 18.5, 40.5, 23.5)


def g_crate(p):
    p.set(seam=True, tone=1.0)
    p.poly([(38, 3), (57, 11.5), (38, 20), (19, 11.5)])
    p.set(tone=0.6)
    p.poly([(19, 11.5), (38, 20), (38, 40), (19, 31)])
    p.set(tone=0.82)
    p.poly([(38, 20), (57, 11.5), (57, 31), (38, 40)])
    p.set(seam=False, tone=0.78)
    p.line([(28.5, 7.2), (47.5, 15.8)], 0.7, cut=True)
    p.line([(28.5, 15.8), (28.5, 35.5)], 0.7, cut=True)


def g_star(p):
    p.ring(26, 9, 50, 33, 2.2, cut=False)
    p.poly([(38, 0), (42, 17), (60, 21), (42, 25), (38, 42), (34, 25), (16, 21), (34, 17)])
    p.ell(35.5, 18.5, 40.5, 23.5, cut=True)


def g_crown(p):
    p.poly([(20, 33), (17, 11), (28, 21), (38, 6), (48, 21), (59, 11), (56, 33)])
    for x, y in ((17, 9), (38, 4), (59, 9)):
        p.ell(x - 2.6, y - 2.6, x + 2.6, y + 2.6)
    p.rect(19.5, 33, 56.5, 39.5, r=1)
    for x in (27, 38, 49):
        p.ell(x - 1.6, 34.7, x + 1.6, 37.9, cut=True)
    p.line([(20.5, 30.5), (55.5, 30.5)], 0.6, cut=True)


def g_crossed_swords(p):
    for f in (lambda q: q, emblems.mirror):
        p.poly(f([(20.5, 33), (53, 3.5), (57, 1.5), (55.5, 6), (23, 35.5)]))
        p.line(f([(19, 28), (27, 37)]), 2.2)
        p.line(f([(21, 35), (15, 40.5)]), 2.4)
        q = f([(14.5, 41.5)])[0]
        p.ell(q[0] - 2, q[1] - 2, q[0] + 2, q[1] + 2)


def g_track(p):
    p.rect(12, 9, 64, 33, r=12)
    p.rect(15.2, 12.2, 60.8, 29.8, r=8.8, erase=True)
    for x in (24, 33, 43, 52):
        p.ell(x - 3, 18, x + 3, 24)


def g_rotor(p):
    for a in (-90, 30, 150):
        t = np.radians(a)
        d = np.array([np.cos(t), np.sin(t)])
        n = np.array([-d[1], d[0]])
        c = np.array(C)
        pts = [c + n * 2.2, c + d * 19 + n * 1.6, c + d * 20.5, c + d * 19 - n * 3.6, c - n * 2.2]
        p.poly([tuple(v) for v in pts])
    p.ell(32, 15, 44, 27)
    p.ell(35.5, 18.5, 40.5, 23.5, cut=True)


def shell(p, x, top, w, h):
    body_top = top + h * 0.34
    p.poly([(x - w / 2, body_top)] + curve((x - w / 2, top + h * 0.34), (x - w * 0.42, top + h * 0.02), (x, top))[:-1] + curve((x, top), (x + w * 0.42, top + h * 0.02), (x + w / 2, top + h * 0.34)) + [(x + w / 2, body_top)])
    p.rect(x - w / 2, body_top - 0.5, x + w / 2, top + h - h * 0.1)
    p.rect(x - w / 2 - 1, top + h - h * 0.12, x + w / 2 + 1, top + h)
    p.line([(x - w / 2, top + h * 0.72), (x + w / 2, top + h * 0.72)], 0.8, cut=True, cap=False)


def g_shell(p):
    shell(p, 38, 1, 14, 40)


def g_two_shells(p):
    shell(p, 30, 5, 11, 36)
    shell(p, 46, 1, 11, 40)


def rocket(p, x, top, w, h):
    p.poly([(x - w / 2, top + h * 0.28), (x, top), (x + w / 2, top + h * 0.28)])
    p.rect(x - w / 2, top + h * 0.27, x + w / 2, top + h * 0.85)
    p.poly([(x - w / 2, top + h * 0.6), (x - w / 2 - w * 0.6, top + h), (x - w / 2, top + h * 0.9)])
    p.poly([(x + w / 2, top + h * 0.6), (x + w / 2 + w * 0.6, top + h), (x + w / 2, top + h * 0.9)])
    p.line([(x - w / 2, top + h * 0.45), (x + w / 2, top + h * 0.45)], 0.7, cut=True, cap=False)


def g_rockets(p):
    rocket(p, 25, 7, 7, 34)
    rocket(p, 51, 7, 7, 34)
    rocket(p, 38, 1, 8, 40)


def g_rocket(p):
    rocket(p, 38, 1, 11, 40)


def g_eye(p):
    top = curve((12, 21), (38, 1), (64, 21))
    bot = curve((64, 21), (38, 41), (12, 21))
    p.poly(top + bot)
    p.poly(curve((17, 21), (38, 6), (59, 21)) + curve((59, 21), (38, 36), (17, 21)), erase=True)
    p.ell(30, 13, 46, 29)
    p.ell(34.5, 17.5, 41.5, 24.5, cut=True)


# ---------------------------------------------------------------- BETA

def g_jaws(p):
    taper(p, curve((12, 16), (38, -2), (64, 16)), 3.2, 3.2)
    taper(p, curve((14, 28), (38, 46), (62, 28)), 3.2, 3.2)
    up = curve((12, 16), (38, -2), (64, 16), 9)[1:-1]
    lo = curve((14, 28), (38, 46), (62, 28), 9)[1:-1]
    for x, y in up:
        p.poly([(x - 2, y + 1), (x + 2, y + 1), (x, y + 8)])
    for x, y in lo:
        p.poly([(x - 2, y - 1), (x + 2, y - 1), (x, y - 7.5)])


def g_claw(p):
    for dx in (-11, 0, 11):
        taper(p, curve((30 + dx, 2), (40 + dx, 18), (44 + dx, 40)), 0.6, 6.2)


def g_maw(p):
    p.ell(17, 0, 59, 42)
    p.ell(22, 5, 54, 37, cut=True)
    for i in range(12):
        a = 2 * np.pi * i / 12
        cx, cy = 38 + 16.4 * np.cos(a), 21 + 16.4 * np.sin(a)
        ix, iy = 38 + 9 * np.cos(a), 21 + 9 * np.sin(a)
        nx, ny = -np.sin(a) * 2.4, np.cos(a) * 2.4
        p.poly([(cx + nx, cy + ny), (cx - nx, cy - ny), (ix, iy)])


def g_pincer(p):
    p.ell(12, 15, 32, 35)
    taper(p, curve((24, 22), (30, 2), (62, 9)), 11, 1)
    taper(p, curve((24, 27), (38, 40), (60, 25)), 9, 1)
    p.line(curve((15, 25), (20, 21), (27, 22)), 0.6, cut=True)


def g_shield_crack(p):
    p.poly([(22, 2), (54, 2), (54, 20), (38, 41), (22, 20)])
    p.line([(36, 2), (40, 11), (34, 18), (41, 26), (37, 33)], 1.6, cut=True)


def g_stinger(p):
    pts = curve((22, 41), (12, 6), (42, 4), 20) + curve((42, 4), (60, 4), (58, 22), 12)[1:]
    taper(p, pts, 8, 3)
    p.poly([(55, 20), (62, 20), (57, 32)])
    for t in (0.2, 0.4, 0.6, 0.78):
        i = int(t * (len(pts) - 1))
        (x0, y0), (x1, y1) = pts[i], pts[i + 1]
        dx, dy = x1 - x0, y1 - y0
        L = np.hypot(dx, dy)
        nx, ny = -dy / L * 4, dx / L * 4
        p.line([(x0 + nx, y0 + ny), (x0 - nx, y0 - ny)], 0.7, cut=True, cap=False)


def g_eye_rays(p):
    for i in range(8):
        a = np.radians(45 * i + 22.5)
        p.line([(38 + 14 * np.cos(a), 21 + 14 * np.sin(a)), (38 + 20 * np.cos(a), 21 + 20 * np.sin(a))], 2.4)
    p.ell(27, 10, 49, 32)
    p.ring(29.5, 12.5, 46.5, 29.5, 1.2)
    p.ell(33.5, 16.5, 42.5, 25.5, cut=True)


def g_hive(p):
    r = 6.3
    for k in range(7):
        if k == 0:
            cx, cy = C
        else:
            a = np.radians(60 * (k - 1))
            cx, cy = C[0] + 12.6 * np.cos(a), C[1] + 12.6 * np.sin(a)
        p.set(tone=1.0 if k == 0 else 0.8)
        p.poly(hexagon(cx, cy, r))
    p.set(tone=0.78)
    p.poly(hexagon(*C, 3.2), cut=True)


GLYPHS = {n: f for n, f in globals().items() if n.startswith("g_") and callable(f)}
emblems.EMBLEMS.update(GLYPHS)
