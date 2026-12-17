"""Procedural materials for the MVLVEN 'desolate' UI theme.

Everything is drawn from scratch with numpy: worn gunmetal plates, chipped edges,
rivets, grime, CRT scan-lines and a muted amber signal colour, reflecting the
grey, exhausted, under-siege tone of Muv-Luv Alternative.
"""
import numpy as np
from PIL import Image, ImageFilter

# ---------------------------------------------------------------- palette
INK = np.array([9, 10, 10], np.float32)          # outlines, deepest shadow
VOID = np.array([14, 16, 16], np.float32)        # recessed panel interiors
GUNMETAL_D = np.array([27, 29, 28], np.float32)  # dark plate
GUNMETAL = np.array([45, 48, 46], np.float32)    # main plate
STEEL = np.array([82, 86, 82], np.float32)       # bevel / worn edge
STEEL_HI = np.array([140, 143, 135], np.float32) # bare-metal scratches, rivet highlights
OLIVE = np.array([52, 55, 45], np.float32)       # UN field olive, used sparingly
AMBER = np.array([205, 150, 52], np.float32)     # signal / active / hover
AMBER_D = np.array([118, 84, 30], np.float32)
RED = np.array([150, 42, 34], np.float32)        # warnings
CRT = np.array([96, 150, 112], np.float32)       # completed / data readouts
PAPER = np.array([170, 164, 146], np.float32)    # recycled field-report paper


def rng(seed):
    return np.random.default_rng(seed)


def value_noise(h, w, cell, seed):
    """Smooth noise in 0..1 by upscaling a coarse random grid."""
    r = rng(seed)
    gh, gw = max(2, h // cell + 2), max(2, w // cell + 2)
    g = (r.random((gh, gw)) * 255).astype(np.uint8)
    im = Image.fromarray(g).resize((gw * cell, gh * cell), Image.BICUBIC)
    return np.asarray(im, np.float32)[:h, :w] / 255


def grain(h, w, seed, amount=1.0):
    r = rng(seed)
    return (r.random((h, w)).astype(np.float32) - 0.5) * amount


def plate(h, w, base=GUNMETAL, seed=0, mottle=0.10, streaks=0.06, grain_amt=0.035):
    """Worn metal plate: mottled paint, faint vertical grime streaks, fine grain."""
    m = value_noise(h, w, 32, seed) * 0.65 + value_noise(h, w, 9, seed + 1) * 0.35
    r = rng(seed + 2)
    g = (r.random((max(2, h // 48 + 2), max(2, w // 3 + 2))) * 255).astype(np.uint8)
    s = np.asarray(Image.fromarray(g).resize((w, h), Image.BICUBIC).filter(ImageFilter.GaussianBlur(1.2)), np.float32) / 255
    shade = 1 + (m - 0.5) * mottle * 2 - np.clip(s - 0.6, 0, 1) * streaks * 3 + grain(h, w, seed + 3, grain_amt)
    # slightly darker towards the bottom, like soot settling
    shade *= np.linspace(1.03, 0.95, h, dtype=np.float32)[:, None]
    return np.clip(base[None, None, :] * shade[..., None], 0, 255)


def scanlines(rgb, strength=0.12, period=3):
    h = rgb.shape[0]
    mask = (np.arange(h) % period == 0).astype(np.float32)[:, None, None]
    return rgb * (1 - mask * strength)


def carbon_grid(h, w, base=VOID, seed=0):
    """Fine diagonal mesh for recessed interiors."""
    y, x = np.mgrid[0:h, 0:w]
    pat = (((x + y) % 4) < 1) * 0.10 + (((x - y) % 4) < 1) * 0.06
    rgb = plate(h, w, base, seed, mottle=0.10, streaks=0.05, grain_amt=0.05)
    return np.clip(rgb * (1 + pat[..., None]), 0, 255)


def to_image(rgb, alpha=None):
    h, w = rgb.shape[:2]
    a = np.full((h, w), 255, np.float32) if alpha is None else alpha
    return Image.fromarray(np.dstack([rgb, a]).round().clip(0, 255).astype(np.uint8), "RGBA")


def rect_mask(h, w, x0, y0, x1, y1, radius=0):
    y, x = np.mgrid[0:h, 0:w]
    m = (x >= x0) & (x < x1) & (y >= y0) & (y < y1)
    if radius:
        for cx, cy in ((x0 + radius, y0 + radius), (x1 - radius - 1, y0 + radius), (x0 + radius, y1 - radius - 1), (x1 - radius - 1, y1 - radius - 1)):
            corner = ((x < x0 + radius) | (x > x1 - radius - 1)) & ((y < y0 + radius) | (y > y1 - radius - 1))
            m &= ~(corner & ((x - cx) ** 2 + (y - cy) ** 2 > radius ** 2) & (np.abs(x - cx) <= radius) & (np.abs(y - cy) <= radius))
    return m


def bevel(rgb, x0, y0, x1, y1, width, light=0.35, dark=0.45, inset=False):
    """Lit top/left and shaded bottom/right edges of a rectangle (inverted if inset)."""
    h, w = rgb.shape[:2]
    y, x = np.mgrid[0:h, 0:w]
    inside = (x >= x0) & (x < x1) & (y >= y0) & (y < y1)
    d_top, d_left = y - y0, x - x0
    d_bot, d_right = y1 - 1 - y, x1 - 1 - x
    lit = inside & ((d_top < width) | (d_left < width)) & ~((d_bot < width) & (d_bot < d_top)) & ~((d_right < width) & (d_right < d_left))
    shd = inside & ((d_bot < width) | (d_right < width)) & ~lit
    k_l, k_d = (1 - dark, 1 + light) if inset else (1 + light, 1 - dark)
    out = rgb.copy()
    out[lit] *= k_l
    out[shd] *= k_d
    return np.clip(out, 0, 255)


def outline(rgb, alpha, x0, y0, x1, y1, color=INK, a=255):
    rgb[y0, x0:x1] = color; rgb[y1 - 1, x0:x1] = color
    rgb[y0:y1, x0] = color; rgb[y0:y1, x1 - 1] = color
    alpha[y0, x0:x1] = a; alpha[y1 - 1, x0:x1] = a; alpha[y0:y1, x0] = a; alpha[y0:y1, x1 - 1] = a


def chip_edges(rgb, x0, y0, x1, y1, width, seed, density=0.012):
    """Bare-metal chips and scratches along a frame band."""
    h, w = rgb.shape[:2]
    r = rng(seed)
    n = value_noise(h, w, 3, seed + 9)
    y, x = np.mgrid[0:h, 0:w]
    band = ((x >= x0) & (x < x1) & (y >= y0) & (y < y1)) & ~((x >= x0 + width) & (x < x1 - width) & (y >= y0 + width) & (y < y1 - width))
    chips = band & (n > 1 - density * 4)
    out = rgb.copy()
    out[chips] = out[chips] * 0.55 + STEEL * 0.45
    # a few long scratches
    for _ in range(max(1, (w + h) // 200)):
        sy, sx = r.integers(0, h), r.integers(0, w)
        ln = r.integers(6, 18)
        horiz = r.random() < 0.5
        for i in range(ln):
            yy, xx = (sy, sx + i) if horiz else (sy + i, sx)
            if 0 <= yy < h and 0 <= xx < w and band[yy, xx]:
                out[yy, xx] = out[yy, xx] * 0.6 + STEEL * 0.4
    return out


def rivet(rgb, alpha, cx, cy, r=2):
    h, w = rgb.shape[:2]
    y, x = np.mgrid[0:h, 0:w]
    d = np.sqrt((x - cx) ** 2 + (y - cy) ** 2)
    m = d <= r
    hl = m & ((x - cx) + (y - cy) < 0)
    rgb[m] = STEEL * 0.8
    rgb[hl] = STEEL_HI
    rgb[(d > r) & (d <= r + 1)] *= 0.6


def hazard(rgb, x0, y0, x1, y1, color=AMBER_D, period=8):
    h, w = rgb.shape[:2]
    y, x = np.mgrid[0:h, 0:w]
    m = (x >= x0) & (x < x1) & (y >= y0) & (y < y1) & (((x + y) // (period // 2)) % 2 == 0)
    rgb[m] = rgb[m] * 0.35 + color * 0.65
