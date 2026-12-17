"""UI components for the desolate theme, built from materials.py."""
import numpy as np
from materials import *


def _canvas(w, h):
    return np.zeros((h, w, 3), np.float32), np.zeros((h, w), np.float32)


def window(w, h, border=12, margin=3, inner="mesh", seed=1, rivets=True, accent=False, slots=(), close_box=None, header=0):
    """Framed window: worn gunmetal frame around a recessed interior.

    inner: 'mesh' (carbon grid), 'plate' (dark plate), 'crt' (scan-lined data panel), 'paper'
    slots: list of (x0, y0, x1, y1) recessed slots drawn into the frame/interior
    close_box: (x0, y0, x1, y1) recessed square for a close button
    header: height of a darker title strip at the top of the interior
    """
    rgb, a = _canvas(w, h)
    x0, y0, x1, y1 = margin, margin, w - margin, h - margin
    frame = plate(h, w, GUNMETAL * 1.1, seed)
    m = rect_mask(h, w, x0, y0, x1, y1, radius=2)
    rgb[m] = frame[m]; a[m] = 255
    rgb = bevel(rgb, x0, y0, x1, y1, 2, 0.45, 0.5)
    rgb = chip_edges(rgb, x0, y0, x1, y1, border - margin, seed)
    ix0, iy0, ix1, iy1 = border, border, w - border, h - border
    if inner == "mesh":
        inn = carbon_grid(h, w, VOID, seed + 5)
    elif inner == "crt":
        inn = scanlines(plate(h, w, GUNMETAL_D * 0.75 + CRT * 0.06, seed + 5, mottle=0.08, streaks=0.03), 0.18)
    elif inner == "paper":
        inn = plate(h, w, PAPER, seed + 5, mottle=0.07, streaks=0.03, grain_amt=0.03)
        yy, xx = np.mgrid[0:h, 0:w]
        vig = 1 - 0.18 * (((xx - w / 2) / (w / 2)) ** 2 + ((yy - h / 2) / (h / 2)) ** 2)
        inn = inn * vig[..., None]
    else:
        inn = plate(h, w, GUNMETAL_D, seed + 5, mottle=0.12, streaks=0.08)
    im = rect_mask(h, w, ix0, iy0, ix1, iy1)
    rgb[im] = inn[im]
    rgb = bevel(rgb, ix0, iy0, ix1, iy1, 2, 0.5, 0.35, inset=True)
    if header:
        hm = rect_mask(h, w, ix0, iy0, ix1, iy0 + header)
        rgb[hm] = rgb[hm] * 0.55 + GUNMETAL_D * 0.45 * 0.6
        rgb[iy0 + header, ix0:ix1] = STEEL * 0.7
    for s in slots:
        sm = rect_mask(h, w, *s)
        rgb[sm] = VOID
        rgb = bevel(rgb, *s, 1, 0.4, 0.3, inset=True)
    if close_box:
        cm = rect_mask(h, w, *close_box)
        rgb[cm] = GUNMETAL_D
        rgb = bevel(rgb, *close_box, 1, 0.5, 0.4, inset=True)
    if accent:
        rgb[y0 + 1, x0 + 6:x0 + 6 + max(12, (x1 - x0) // 5)] = AMBER
    outline(rgb, a, x0, y0, x1, y1)
    outline(rgb, a, ix0 - 1, iy0 - 1, ix1 + 1, iy1 + 1, INK * 1.0)
    if rivets and border - margin >= 6:
        rr = 2 if border - margin >= 8 else 1
        c = margin + (border - margin) // 2
        for cx, cy in ((c, c), (w - 1 - c, c), (c, h - 1 - c), (w - 1 - c, h - 1 - c)):
            rivet(rgb, a, cx, cy, rr)
    return to_image(rgb, a)


def panel(w, h, base=GUNMETAL_D, seed=2, border=1, crt=False, margin=0):
    rgb, a = _canvas(w, h)
    p = plate(h, w, base, seed)
    if crt:
        p = scanlines(p, 0.15)
    m = rect_mask(h, w, margin, margin, w - margin, h - margin)
    rgb[m] = p[m]; a[m] = 255
    if border:
        rgb = bevel(rgb, margin, margin, w - margin, h - margin, border, 0.3, 0.4)
        outline(rgb, a, margin, margin, w - margin, h - margin)
    return to_image(rgb, a)


def button(w, h, state="normal", seed=3, margin=1):
    """state: normal | hover | pressed | disabled | selected"""
    rgb, a = _canvas(w, h)
    base = {"normal": GUNMETAL, "hover": GUNMETAL * 1.18, "pressed": GUNMETAL_D, "disabled": GUNMETAL_D * 0.8, "selected": GUNMETAL * 1.1}[state]
    p = plate(h, w, base, seed, mottle=0.12, streaks=0.06)
    x0, y0, x1, y1 = margin, margin, w - margin, h - margin
    m = rect_mask(h, w, x0, y0, x1, y1, radius=2)
    rgb[m] = p[m]; a[m] = 255
    rgb = bevel(rgb, x0, y0, x1, y1, 1 if h < 30 else 2, 0.45, 0.5, inset=(state == "pressed"))
    if state in ("hover", "selected"):
        rgb[y1 - 2, x0 + 2:x1 - 2] = AMBER
        rgb[y0 + 1:y1 - 1, x0 + 1] = rgb[y0 + 1:y1 - 1, x0 + 1] * 0.4 + AMBER * 0.6
    if state == "disabled":
        rgb = rgb * 0.7 + GUNMETAL_D * 0.3
    outline(rgb, a, x0, y0, x1, y1)
    return to_image(rgb, a)


def button_strip(w, h, states, seed=3):
    """Several button frames side by side (HOI4 multi-frame sprites)."""
    from PIL import Image
    fw = w // len(states)
    out = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    for i, s in enumerate(states):
        out.alpha_composite(button(fw, h, s, seed), (i * fw, 0))
    return out


def bar(w, h, seed=4, accent=True):
    """Horizontal header/footer bar with a stencil accent stripe."""
    rgb, a = _canvas(w, h)
    p = plate(h, w, GUNMETAL, seed)
    rgb[:] = p; a[:] = 255
    rgb = bevel(rgb, 0, 0, w, h, 2, 0.4, 0.5)
    if accent and h >= 16:
        hazard(rgb, 4, h - 5, min(w - 4, 4 + max(24, w // 8)), h - 3)
        rgb[2, 4:w - 4] = rgb[2, 4:w - 4] * 0.5 + STEEL * 0.5
    outline(rgb, a, 0, 0, w, h)
    return to_image(rgb, a)


def state_tile(w, h, state, seed=5, margin=2):
    """Tech / focus item backgrounds.
    state: unavailable | available | researching | researched | branch
    """
    rgb, a = _canvas(w, h)
    base = {"unavailable": GUNMETAL_D * 0.8, "available": GUNMETAL, "researching": GUNMETAL * 0.95 + AMBER_D * 0.15,
            "researched": GUNMETAL_D * 0.7 + CRT * 0.22, "branch": GUNMETAL_D}[state]
    p = plate(h, w, base, seed, mottle=0.15)
    if state == "researched":
        p = scanlines(p, 0.12)
    x0, y0, x1, y1 = margin, margin, w - margin, h - margin
    m = rect_mask(h, w, x0, y0, x1, y1, radius=2)
    rgb[m] = p[m]; a[m] = 255
    rgb = bevel(rgb, x0, y0, x1, y1, 2, 0.35, 0.45)
    edge = {"unavailable": STEEL * 0.45, "available": STEEL, "researching": AMBER, "researched": CRT, "branch": STEEL * 0.6}[state]
    for (yy0, yy1, xx0, xx1) in ((y0, y0 + 1, x0, x1), (y1 - 1, y1, x0, x1), (y0, y1, x0, x0 + 1), (y0, y1, x1 - 1, x1)):
        rgb[yy0:yy1, xx0:xx1] = edge
    if state in ("available", "researching"):
        L = max(6, min(w, h) // 6)
        rgb[y0 + 2, x0 + 2:x0 + 2 + L] = AMBER if state == "researching" else STEEL_HI
        rgb[y0 + 2:y0 + 2 + L, x0 + 2] = AMBER if state == "researching" else STEEL_HI
    if state == "unavailable":
        rgb = rgb * 0.85
    outline(rgb, a, x0 - 1 if x0 else 0, y0 - 1 if y0 else 0, x1 + 1 if x1 < w else w, y1 + 1 if y1 < h else h)
    return to_image(rgb, a)
