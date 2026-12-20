"""Shared helpers for MVLVEN's generated art (focus icons, event pictures, screens).

Everything is drawn from scratch with Pillow and numpy: no photos, no other mods' art.
"""
import math
import os

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

ROOT = os.path.normpath(os.path.join(os.path.dirname(__file__), "..", ".."))

INK = (10, 11, 12)
GUNMETAL_D = (27, 29, 28)
GUNMETAL = (45, 48, 46)
STEEL = (82, 86, 82)
STEEL_HI = (150, 152, 144)
PAPER = (214, 208, 190)
AMBER = (214, 158, 58)
RED = (168, 48, 38)
CRT = (96, 150, 112)


def rng(seed):
    return np.random.default_rng(seed)


def noise(w, h, cell, seed):
    """Smooth value noise in 0..1."""
    r = rng(seed)
    g = (r.random((h // cell + 3, w // cell + 3)) * 255).astype(np.uint8)
    im = Image.fromarray(g).resize(((w // cell + 3) * cell, (h // cell + 3) * cell), Image.BICUBIC)
    return np.asarray(im, np.float32)[:h, :w] / 255


def fbm(w, h, seed, cells=(160, 80, 40, 20, 10)):
    out = np.zeros((h, w), np.float32)
    amp, tot = 1.0, 0.0
    for i, c in enumerate(cells):
        out += noise(w, h, max(2, c), seed + i * 17) * amp
        tot += amp
        amp *= 0.55
    return out / tot


def save(img, rel):
    """Save an RGBA/RGB image as .dds (or .png) under the repo root."""
    path = os.path.join(ROOT, rel)
    os.makedirs(os.path.dirname(path), exist_ok=True)
    if img.mode not in ("RGBA", "RGB"):
        img = img.convert("RGBA")
    if rel.endswith(".dds") and img.mode == "RGB":
        img = img.convert("RGBA")
    img.save(path)
    return path


def to_img(rgb, alpha=None):
    a = np.clip(rgb, 0, 255).astype(np.uint8)
    im = Image.fromarray(a, "RGB")
    if alpha is not None:
        im.putalpha(Image.fromarray(np.clip(alpha, 0, 255).astype(np.uint8), "L"))
    return im


def paint(rgb, mask, color, alpha=1.0, blur=0):
    if isinstance(mask, Image.Image):
        if blur:
            mask = mask.filter(ImageFilter.GaussianBlur(blur))
        m = np.asarray(mask, np.float32) / 255
    else:
        m = mask
    m = (m * alpha)[..., None]
    rgb[:] = rgb * (1 - m) + np.array(color, np.float32) * m


def add_glow(rgb, cx, cy, radius, color, strength=1.0):
    h, w = rgb.shape[:2]
    yy, xx = np.mgrid[0:h, 0:w]
    d = np.hypot(xx - cx, yy - cy) / radius
    g = np.clip(1 - d, 0, 1) ** 2 * strength
    rgb[:] = rgb + np.array(color, np.float32) * g[..., None]


def grade(rgb, seed, grain=6.0, vignette=0.45, tint=None, lift=0):
    h, w = rgb.shape[:2]
    if tint is not None:
        lum = rgb.mean(axis=2, keepdims=True)
        rgb[:] = rgb * 0.75 + lum * 0.25
        rgb[:] = rgb * (np.array(tint, np.float32) / 255)
    yy, xx = np.mgrid[0:h, 0:w]
    d = np.hypot((xx - w / 2) / (w / 2), (yy - h / 2) / (h / 2))
    rgb[:] = rgb * (1 - vignette * np.clip(d - 0.35, 0, 1) ** 1.4)[..., None]
    rgb[:] = rgb + rng(seed).normal(0, grain, (h, w, 1))
    rgb[:] = rgb + lift
    return rgb


def gradient(w, h, stops):
    """Vertical gradient. stops: list of (t, (r,g,b))."""
    t = np.linspace(0, 1, h)
    out = np.zeros((h, 3), np.float32)
    for c in range(3):
        out[:, c] = np.interp(t, [s[0] for s in stops], [s[1][c] for s in stops])
    return np.broadcast_to(out[:, None, :], (h, w, 3)).copy()


def mask(w, h):
    m = Image.new("L", (w, h), 0)
    return m, ImageDraw.Draw(m)


def downsample(img, size):
    return img.resize(size, Image.LANCZOS)
