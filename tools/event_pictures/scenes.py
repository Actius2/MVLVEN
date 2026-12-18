"""Procedural event pictures for MVLVEN.

    python3 tools/event_pictures/scenes.py [preview.png]

Paints a set of original, muted scenes in the mod's desolate style (no
copyrighted art) at 3x size, scales them down to the 210x176 event-picture
size with antialiasing, and saves them as gfx/event_pictures/mvlv_scene_*.dds.
interface/MVLV_flavor_event_pictures.gfx registers them as GFX_mvlv_scene_*.
"""
import math
import os
import sys

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

ROOT = os.path.normpath(os.path.join(os.path.dirname(__file__), "..", ".."))
OUT = os.path.join(ROOT, "gfx", "event_pictures")
W, H = 210, 176
NEWS = (397, 153)  # news event picture size
S = 3
w, h = W * S, H * S


def rng(seed):
    return np.random.default_rng(seed)


def gradient(top, bottom, horizon=1.0, curve=1.0):
    t = np.clip(np.linspace(0, 1, h)[:, None] / horizon, 0, 1) ** curve
    top, bottom = np.array(top, np.float32), np.array(bottom, np.float32)
    col = top * (1 - t[..., None]) + bottom * t[..., None]
    return np.broadcast_to(col, (h, w, 3)).copy()


def noise(cell, seed):
    r = rng(seed)
    g = (r.random((h // cell + 2, w // cell + 2)) * 255).astype(np.uint8)
    im = Image.fromarray(g).resize(((w // cell + 2) * cell, (h // cell + 2) * cell), Image.BICUBIC)
    return np.asarray(im, np.float32)[:h, :w] / 255


def layer():
    return Image.new("L", (w, h), 0)


def paint(rgb, mask, color, alpha=1.0, blur=0):
    if blur:
        mask = mask.filter(ImageFilter.GaussianBlur(blur))
    m = np.asarray(mask, np.float32)[..., None] / 255 * alpha
    rgb[:] = rgb * (1 - m) + np.array(color, np.float32) * m


def glow(rgb, cx, cy, radius, color, strength=1.0):
    yy, xx = np.mgrid[0:h, 0:w]
    d = np.hypot(xx - cx, yy - cy) / radius
    g = np.clip(1 - d, 0, 1) ** 2 * strength
    rgb[:] = rgb + np.array(color, np.float32) * g[..., None]


def fog(rgb, y0, y1, color, alpha, seed):
    n = noise(60, seed)
    t = np.clip((np.arange(h)[:, None] - y0) / max(1, y1 - y0), 0, 1)
    t = np.sin(t * math.pi) * (0.6 + 0.4 * n)
    m = (t * alpha)[..., None]
    rgb[:] = rgb * (1 - m) + np.array(color, np.float32) * m


def skyline(draw, base, seed, min_h, max_h, min_w=18, max_w=60, broken=0.5, dome_at=None):
    r = rng(seed)
    x = -10
    while x < w + 10:
        bw = int(r.integers(min_w, max_w))
        bh = int(r.integers(min_h, max_h))
        top = base - bh
        if r.random() < broken:  # jagged, shelled roofline
            pts = [(x, base)]
            steps = int(r.integers(3, 7))
            for i in range(steps + 1):
                px = x + bw * i / steps
                pts.append((px, top + r.integers(0, max(2, bh // 2))))
            pts.append((x + bw, base))
            draw.polygon(pts, fill=255)
        else:
            draw.rectangle([x, top, x + bw, base], fill=255)
            if r.random() < 0.3:
                draw.rectangle([x + bw * 0.4, top - bh * 0.25, x + bw * 0.55, top], fill=255)
        x += bw + int(r.integers(-4, 6))
    if dome_at:
        cx, rad = dome_at
        draw.rectangle([cx - rad, base - rad * 2.2, cx + rad, base], fill=255)
        draw.pieslice([cx - rad, base - rad * 3.2, cx + rad, base - rad * 1.2], 180, 360, fill=255)
        draw.rectangle([cx - rad * 0.12, base - rad * 3.9, cx + rad * 0.12, base - rad * 3.0], fill=255)
        # shell damage bite
        draw.ellipse([cx + rad * 0.2, base - rad * 3.0, cx + rad * 0.9, base - rad * 2.3], fill=0)


def smoke(rgb, x, y, height, seed, color=(40, 40, 40), alpha=0.7):
    r = rng(seed)
    m = layer()
    d = ImageDraw.Draw(m)
    for i in range(40):
        t = i / 40
        cx = x + math.sin(t * 5 + seed) * 18 * t + t * 60
        cy = y - height * t
        rad = 8 + 40 * t
        d.ellipse([cx - rad, cy - rad * 0.8, cx + rad, cy + rad * 0.8], fill=int(200 * (1 - t * 0.7)))
    paint(rgb, m, color, alpha, blur=10)


def tsf(draw, cx, base, scale, pose=0):
    """Blocky humanoid TSF silhouette (original design)."""
    s = scale
    # legs
    draw.polygon([(cx - 14 * s, base), (cx - 9 * s, base - 46 * s), (cx - 2 * s, base - 46 * s), (cx - 6 * s, base)], fill=255)
    draw.polygon([(cx + 14 * s, base), (cx + 9 * s, base - 46 * s), (cx + 2 * s, base - 46 * s), (cx + 6 * s, base)], fill=255)
    draw.rectangle([cx - 17 * s, base - 4 * s, cx - 4 * s, base], fill=255)
    draw.rectangle([cx + 4 * s, base - 4 * s, cx + 17 * s, base], fill=255)
    # waist + torso
    draw.polygon([(cx - 11 * s, base - 46 * s), (cx + 11 * s, base - 46 * s), (cx + 15 * s, base - 76 * s), (cx - 15 * s, base - 76 * s)], fill=255)
    # shoulders
    draw.polygon([(cx - 26 * s, base - 72 * s), (cx - 14 * s, base - 80 * s), (cx - 12 * s, base - 66 * s), (cx - 24 * s, base - 60 * s)], fill=255)
    draw.polygon([(cx + 26 * s, base - 72 * s), (cx + 14 * s, base - 80 * s), (cx + 12 * s, base - 66 * s), (cx + 24 * s, base - 60 * s)], fill=255)
    # arms
    draw.polygon([(cx - 24 * s, base - 62 * s), (cx - 18 * s, base - 63 * s), (cx - 20 * s, base - 38 * s), (cx - 26 * s, base - 38 * s)], fill=255)
    draw.polygon([(cx + 24 * s, base - 62 * s), (cx + 18 * s, base - 63 * s), (cx + 20 * s, base - 38 * s), (cx + 26 * s, base - 38 * s)], fill=255)
    # head with sensor mast
    draw.polygon([(cx - 6 * s, base - 76 * s), (cx + 6 * s, base - 76 * s), (cx + 5 * s, base - 86 * s), (cx - 5 * s, base - 86 * s)], fill=255)
    draw.polygon([(cx + 2 * s, base - 86 * s), (cx + 4 * s, base - 86 * s), (cx + 10 * s, base - 97 * s)], fill=255)
    # jump units on the back
    draw.polygon([(cx - 14 * s, base - 50 * s), (cx - 24 * s, base - 44 * s), (cx - 26 * s, base - 30 * s), (cx - 16 * s, base - 36 * s)], fill=255)
    draw.polygon([(cx + 14 * s, base - 50 * s), (cx + 24 * s, base - 44 * s), (cx + 26 * s, base - 30 * s), (cx + 16 * s, base - 36 * s)], fill=255)
    # assault cannon
    if pose:
        draw.polygon([(cx + 22 * s, base - 44 * s), (cx + 58 * s, base - 50 * s), (cx + 58 * s, base - 45 * s), (cx + 22 * s, base - 38 * s)], fill=255)


def finish(rgb, seed, grade=(1.0, 1.0, 1.0), vignette=0.55, grain=6.0):
    yy, xx = np.mgrid[0:h, 0:w]
    d = np.hypot((xx - w / 2) / (w / 2), (yy - h / 2) / (h / 2))
    rgb *= (1 - vignette * np.clip(d - 0.35, 0, 1) ** 1.4)[..., None]
    rgb *= np.array(grade, np.float32)
    # desaturate toward the mod's muted look
    lum = rgb.mean(-1, keepdims=True)
    rgb[:] = lum + (rgb - lum) * 0.72
    rgb += (rng(seed).random((h, w, 1)) - 0.5) * grain
    return Image.fromarray(np.clip(rgb, 0, 255).astype(np.uint8), "RGB")


def downscale(big, size, crop=None):
    if crop:
        big = big.crop(crop)
    im = big.resize(size, Image.LANCZOS)
    a = np.asarray(im, np.float32)
    a[::3] *= 0.93  # faint scanlines at final size
    return Image.fromarray(np.clip(a, 0, 255).astype(np.uint8), "RGB")


# ---------------------------------------------------------------- scenes
def ruined_city():
    rgb = gradient((52, 50, 50), (150, 112, 78), horizon=0.75, curve=1.4)
    glow(rgb, w * 0.7, h * 0.66, w * 0.5, (70, 40, 10), 0.8)
    m = layer(); skyline(ImageDraw.Draw(m), int(h * 0.74), 3, 40, 110, broken=0.3)
    paint(rgb, m, (78, 70, 66), 0.8, blur=3)
    m = layer(); skyline(ImageDraw.Draw(m), int(h * 0.84), 7, 60, 170, broken=0.7, dome_at=(w * 0.38, 46))
    paint(rgb, m, (28, 27, 27))
    smoke(rgb, w * 0.62, h * 0.8, h * 0.8, 4, (62, 58, 56), 0.75)
    smoke(rgb, w * 0.15, h * 0.85, h * 0.6, 9, (70, 64, 60), 0.6)
    m = layer(); ImageDraw.Draw(m).rectangle([0, h * 0.84, w, h], fill=255)
    paint(rgb, m, (20, 19, 19))
    fog(rgb, h * 0.6, h * 0.95, (110, 90, 70), 0.25, 5)
    return finish(rgb, 1)


def hangar():
    rgb = gradient((18, 20, 22), (40, 42, 44))
    m = layer(); d = ImageDraw.Draw(m)
    for i in range(7):  # roof trusses
        x = i * w / 6
        d.line([(x, 0), (w / 2 + (x - w / 2) * 0.55, h * 0.32)], fill=255, width=6)
    d.rectangle([0, h * 0.3, w, h * 0.33], fill=255)
    paint(rgb, m, (50, 54, 56), 0.9)
    for x in (0.2, 0.5, 0.8):
        glow(rgb, w * x, h * 0.34, w * 0.28, (110, 100, 70), 0.9)
        m = layer(); ImageDraw.Draw(m).polygon([(w * x - 10, h * 0.34), (w * x + 10, h * 0.34), (w * x + 110, h), (w * x - 110, h)], fill=120)
        paint(rgb, m, (150, 140, 110), 0.18, blur=18)
    m = layer(); d = ImageDraw.Draw(m)
    tsf(d, w * 0.5, h * 0.92, 4.2)
    # gantry
    d.rectangle([w * 0.22, h * 0.45, w * 0.26, h], fill=255)
    d.rectangle([w * 0.74, h * 0.45, w * 0.78, h], fill=255)
    d.rectangle([w * 0.22, h * 0.45, w * 0.78, h * 0.48], fill=255)
    paint(rgb, m, (14, 15, 16))
    m = layer(); ImageDraw.Draw(m).ellipse([w * 0.47, h * 0.92 - 4.2 * 84, w * 0.49, h * 0.92 - 4.2 * 82], fill=255)
    paint(rgb, m, (220, 170, 70), 1.0, blur=2)
    m = layer(); ImageDraw.Draw(m).rectangle([0, h * 0.92, w, h], fill=255)
    paint(rgb, m, (24, 25, 26))
    return finish(rgb, 2, vignette=0.7)


def refugee_camp():
    rgb = gradient((64, 66, 68), (112, 110, 104), horizon=0.7)
    fog(rgb, h * 0.3, h * 0.8, (140, 138, 132), 0.3, 11)
    r = rng(12)
    for row, (y, sc, col) in enumerate(((0.62, 0.5, (84, 84, 80)), (0.72, 0.75, (60, 60, 58)), (0.86, 1.1, (36, 36, 35)))):
        m = layer(); d = ImageDraw.Draw(m)
        x = -20 + r.integers(0, 30)
        while x < w + 20:
            tw = int((40 + r.integers(0, 60)) * sc)
            th = int((22 + r.integers(0, 22)) * sc)
            yb = h * y + r.integers(-6, 6) * sc
            if r.random() < 0.35:  # long barracks tent
                d.polygon([(x, yb), (x + 10 * sc, yb - th), (x + tw * 1.6, yb - th), (x + tw * 1.6 + 10 * sc, yb)], fill=255)
                tw = int(tw * 1.6 + 10 * sc)
            else:
                d.polygon([(x, yb), (x + tw * r.uniform(0.35, 0.65), yb - th), (x + tw, yb)], fill=255)
            x += tw + int(r.integers(2, 26) * sc)
        d.rectangle([0, h * y, w, h], fill=255)
        paint(rgb, m, col)
        if row:
            m = layer(); d = ImageDraw.Draw(m)
            for _ in range(5 * row):
                lx = r.uniform(0, w); ly = h * y - r.uniform(2, 10) * sc
                d.rectangle([lx, ly, lx + 4 * sc, ly + 3 * sc], fill=255)
            paint(rgb, m, (200, 150, 80), 0.8, blur=2)
    # fence and floodlight tower
    m = layer(); d = ImageDraw.Draw(m)
    for i in range(0, w, 34):
        d.line([(i, h * 0.95), (i, h * 0.78)], fill=255, width=4)
    for k in range(4):
        d.line([(0, h * (0.8 + k * 0.035)), (w, h * (0.8 + k * 0.035))], fill=200, width=2)
    d.rectangle([w * 0.83, h * 0.25, w * 0.845, h * 0.86], fill=255)
    d.rectangle([w * 0.81, h * 0.24, w * 0.87, h * 0.27], fill=255)
    paint(rgb, m, (22, 22, 22))
    glow(rgb, w * 0.84, h * 0.25, w * 0.3, (150, 140, 110), 0.7)
    m = layer(); ImageDraw.Draw(m).polygon([(w * 0.82, h * 0.27), (w * 0.86, h * 0.27), (w * 0.6, h), (w * 0.2, h)], fill=110)
    paint(rgb, m, (170, 165, 140), 0.18, blur=20)
    return finish(rgb, 3)


def hive_horizon():
    rgb = gradient((40, 34, 36), (122, 92, 70), horizon=0.72, curve=1.6)
    glow(rgb, w * 0.62, h * 0.7, w * 0.55, (60, 30, 20), 0.9)
    # laser beams climbing into the sky
    for i, (x, ang) in enumerate(((0.55, -0.22), (0.6, 0.05), (0.66, 0.3), (0.7, 0.12))):
        m = layer(); d = ImageDraw.Draw(m)
        x0, y0 = w * x, h * 0.66
        d.line([(x0, y0), (x0 + math.sin(ang) * h, y0 - math.cos(ang) * h)], fill=255, width=5)
        paint(rgb, m, (255, 210, 190), 0.85, blur=2)
        paint(rgb, m, (220, 80, 60), 0.5, blur=12)
    # the hive monument
    m = layer(); d = ImageDraw.Draw(m)
    cx, base = w * 0.62, h * 0.7
    d.polygon([(cx - 70, base), (cx - 20, base - 150), (cx - 8, base - 210), (cx + 6, base - 215), (cx + 22, base - 140), (cx + 80, base)], fill=255)
    for a in (-1, 1):
        d.polygon([(cx + a * 30, base - 100), (cx + a * 90, base - 130), (cx + a * 40, base - 80)], fill=255)
    paint(rgb, m, (58, 46, 46), 0.95, blur=2)
    fog(rgb, h * 0.55, h * 0.85, (130, 96, 74), 0.4, 21)
    # wasteland and a wrecked TSF in the foreground
    m = layer(); d = ImageDraw.Draw(m)
    pts = [(0, h)] + [(x, h * 0.8 + 12 * math.sin(x / 37) + 8 * math.sin(x / 13)) for x in range(0, w + 10, 10)] + [(w, h)]
    d.polygon(pts, fill=255)
    tsf(d, w * 0.16, h * 0.86, 1.6)
    paint(rgb, m, (24, 21, 21))
    return finish(rgb, 4)


def war_room():
    rgb = gradient((10, 13, 14), (18, 22, 22))
    # big map screen
    sx0, sy0, sx1, sy1 = w * 0.1, h * 0.1, w * 0.9, h * 0.62
    m = layer(); ImageDraw.Draw(m).rectangle([sx0, sy0, sx1, sy1], fill=255)
    paint(rgb, m, (22, 46, 40))
    n = noise(70, 31)
    yy, xx = np.mgrid[0:h, 0:w]
    inside = (xx > sx0) & (xx < sx1) & (yy > sy0) & (yy < sy1)
    contour = (np.abs(((n * 9) % 1) - 0.5) < 0.04) & inside
    land = (n > 0.52) & inside
    rgb[land] = rgb[land] * 0.6 + np.array([60, 100, 80]) * 0.4
    rgb[contour] = np.array([110, 190, 150])
    for gx in np.arange(sx0, sx1, 40):
        rgb[int(sy0):int(sy1), int(gx)] = rgb[int(sy0):int(sy1), int(gx)] * 0.7 + np.array([60, 110, 90]) * 0.3
    for gy in np.arange(sy0, sy1, 40):
        rgb[int(gy), int(sx0):int(sx1)] = rgb[int(gy), int(sx0):int(sx1)] * 0.7 + np.array([60, 110, 90]) * 0.3
    # red BETA marks
    r = rng(33)
    m = layer(); d = ImageDraw.Draw(m)
    for _ in range(9):
        x, y = r.uniform(sx0 + 40, sx1 - 40), r.uniform(sy0 + 30, sy1 - 30)
        d.ellipse([x - 7, y - 7, x + 7, y + 7], outline=255, width=3)
    paint(rgb, m, (210, 70, 50))
    glow(rgb, w / 2, h * 0.36, w * 0.6, (20, 50, 40), 0.8)
    # officers in silhouette
    m = layer(); d = ImageDraw.Draw(m)
    for x, sc in ((0.22, 1.0), (0.4, 1.1), (0.63, 0.95), (0.8, 1.05)):
        cx, base = w * x, h
        d.ellipse([cx - 16 * sc, base - 165 * sc, cx + 16 * sc, base - 130 * sc], fill=255)
        d.polygon([(cx - 42 * sc, base), (cx - 36 * sc, base - 118 * sc), (cx, base - 132 * sc), (cx + 36 * sc, base - 118 * sc), (cx + 42 * sc, base)], fill=255)
    d.rectangle([0, h * 0.8, w, h], fill=255)
    paint(rgb, m, (6, 8, 8))
    return finish(rgb, 5, vignette=0.65)


def treaty_hall():
    rgb = gradient((26, 28, 30), (52, 54, 54))
    glow(rgb, w / 2, h * 0.1, w * 0.8, (90, 86, 70), 0.6)
    # banners (plain, no real flags)
    for i, col in enumerate(((78, 92, 120), (120, 116, 104), (96, 70, 62), (82, 96, 80), (110, 100, 70))):
        x = w * (0.12 + i * 0.19)
        m = layer(); ImageDraw.Draw(m).polygon([(x - 26, h * 0.08), (x + 26, h * 0.08), (x + 26, h * 0.5), (x, h * 0.44), (x - 26, h * 0.5)], fill=255)
        paint(rgb, m, col, 0.9)
        m = layer(); ImageDraw.Draw(m).line([(x - 26, h * 0.08), (x - 26, h * 0.5)], fill=255, width=3)
        paint(rgb, m, (20, 20, 20), 0.5)
    # long table with chairs, in perspective
    m = layer(); d = ImageDraw.Draw(m)
    d.polygon([(w * 0.08, h * 0.95), (w * 0.92, h * 0.95), (w * 0.7, h * 0.62), (w * 0.3, h * 0.62)], fill=255)
    paint(rgb, m, (62, 52, 42))
    m = layer(); d = ImageDraw.Draw(m)
    for k in range(5):
        t = k / 4
        y = h * (0.62 + 0.33 * t)
        xl = w * (0.3 - 0.22 * t)
        xr = w * (0.7 + 0.22 * t)
        sc = 0.5 + 0.7 * t
        for x in (xl - 20 * sc, xr + 20 * sc):
            d.rectangle([x - 14 * sc, y - 70 * sc, x + 14 * sc, y], fill=255)
            d.ellipse([x - 11 * sc, y - 96 * sc, x + 11 * sc, y - 72 * sc], fill=255)
    paint(rgb, m, (16, 16, 17))
    m = layer(); d = ImageDraw.Draw(m)
    for k in range(6):  # papers
        t = k / 5
        y = h * (0.66 + 0.26 * t)
        d.rectangle([w * 0.47 - 10 - 20 * t, y, w * 0.47 + 6 + 8 * t, y + 6 + 6 * t], fill=255)
    paint(rgb, m, (190, 184, 166), 0.9)
    return finish(rgb, 6)


def factory_night():
    rgb = gradient((14, 16, 22), (54, 40, 30), horizon=0.8)
    glow(rgb, w * 0.5, h * 0.75, w * 0.6, (120, 60, 20), 0.9)
    m = layer(); d = ImageDraw.Draw(m)
    for x, hh in ((0.12, 0.5), (0.2, 0.62), (0.62, 0.55), (0.7, 0.45), (0.85, 0.58)):
        d.rectangle([w * x, h * (1 - hh), w * x + 22, h], fill=255)
    d.polygon([(0, h * 0.7)] + [(w * k / 8 + (w / 16 if j else 0), h * (0.62 if j else 0.7)) for k in range(8) for j in (0, 1)] + [(w, h * 0.7), (w, h), (0, h)], fill=255)
    paint(rgb, m, (18, 16, 16))
    for x in (0.12, 0.2, 0.62, 0.85):
        smoke(rgb, w * x + 10, h * 0.4, h * 0.5, int(x * 100), (50, 44, 42), 0.55)
    # lit windows
    r = rng(44)
    m = layer(); d = ImageDraw.Draw(m)
    for _ in range(60):
        x, y = r.uniform(0, w), r.uniform(h * 0.74, h * 0.95)
        d.rectangle([x, y, x + 8, y + 5], fill=255)
    paint(rgb, m, (230, 160, 70), 0.9, blur=1)
    # sparks
    m = layer(); d = ImageDraw.Draw(m)
    for _ in range(80):
        x, y = r.normal(w * 0.45, 60), r.normal(h * 0.8, 20)
        d.point((x, y), fill=255)
    paint(rgb, m, (255, 210, 120), 1.0)
    return finish(rgb, 7)


def arctic_front():
    rgb = gradient((92, 100, 108), (176, 180, 182), horizon=0.7)
    fog(rgb, h * 0.2, h * 0.75, (200, 204, 206), 0.35, 51)
    # tracer streaks
    r = rng(52)
    m = layer(); d = ImageDraw.Draw(m)
    for _ in range(14):
        x, y = r.uniform(w * 0.3, w), r.uniform(h * 0.2, h * 0.55)
        d.line([(x, y), (x - 70, y + 24)], fill=255, width=3)
    paint(rgb, m, (240, 190, 110), 0.85, blur=1)
    # distant TSFs jumping
    m = layer(); d = ImageDraw.Draw(m)
    tsf(d, w * 0.72, h * 0.42, 0.9, pose=1)
    tsf(d, w * 0.86, h * 0.5, 0.7, pose=1)
    paint(rgb, m, (70, 74, 80), 0.9, blur=1)
    # trench line and snow
    m = layer(); d = ImageDraw.Draw(m)
    pts = [(0, h)] + [(x, h * 0.74 + 10 * math.sin(x / 50)) for x in range(0, w + 10, 10)] + [(w, h)]
    d.polygon(pts, fill=255)
    paint(rgb, m, (214, 218, 220))
    m = layer(); d = ImageDraw.Draw(m)
    d.polygon([(0, h * 0.86), (w, h * 0.8), (w, h * 0.86), (0, h * 0.92)], fill=255)
    for i in range(0, w, 26):
        d.rectangle([i, h * 0.8 - 10, i + 14, h * 0.86], fill=255)
    paint(rgb, m, (44, 46, 48))
    return finish(rgb, 8, grade=(0.96, 0.99, 1.04))


SCENES = {
    "ruined_city": ruined_city,
    "hangar": hangar,
    "refugee_camp": refugee_camp,
    "hive_horizon": hive_horizon,
    "war_room": war_room,
    "treaty_hall": treaty_hall,
    "factory_night": factory_night,
    "arctic_front": arctic_front,
}


def main():
    ims = {}
    nh = int(w * NEWS[1] / NEWS[0])
    for name, fn in SCENES.items():
        big = fn()
        im = downscale(big, (W, H))
        im.convert("RGBA").save(os.path.join(OUT, f"mvlv_scene_{name}.dds"))
        y0 = int((h - nh) * 0.45)
        downscale(big, NEWS, (0, y0, w, y0 + nh)).convert("RGBA").save(os.path.join(OUT, f"mvlv_news_{name}.dds"))
        ims[name] = im
    gfx = ["spriteTypes = {"]
    for name in SCENES:
        for kind in ("scene", "news"):
            gfx += ["\tspriteType = {", f'\t\tname = "GFX_mvlv_{kind}_{name}"',
                    f'\t\ttexturefile = "gfx/event_pictures/mvlv_{kind}_{name}.dds"', "\t}"]
    gfx.append("}")
    with open(os.path.join(ROOT, "interface", "MVLV_flavor_event_pictures.gfx"), "w", newline="\n") as f:
        f.write("\n".join(gfx) + "\n")
    if len(sys.argv) > 1:
        sheet = Image.new("RGB", (W * 4 + 30, H * 2 + 10), (12, 12, 12))
        for i, im in enumerate(ims.values()):
            sheet.paste(im, ((i % 4) * (W + 10), (i // 4) * (H + 10)))
        sheet = sheet.resize((sheet.width * 2, sheet.height * 2), Image.LANCZOS)
        sheet.save(sys.argv[1])
    print(len(SCENES), "scenes")


if __name__ == "__main__":
    main()
