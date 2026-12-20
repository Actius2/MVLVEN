"""Super-event window chrome and modifier icons for MVLVEN, drawn from scratch.

Writes:
  gfx/interface/superevent/mvlv_frame.dds        256x256 cornered tile, 40 px border
  gfx/interface/superevent/mvlv_title_plate.dds  620x44 title plate
  gfx/interface/superevent/mvlv_button.dds       3 frames (normal, hover, pressed), each 180x40
  gfx/interface/state_modifiers/mvlv_gravity_anomaly.dds  32x32 modifier icon
  gfx/interface/state_modifiers/mvlv_strait_blast.dds     32x32 modifier icon
"""
import os
import sys

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

sys.path.insert(0, os.path.dirname(__file__))
from common import fbm, save  # noqa: E402


def metal(w, h, seed, base=(38, 40, 40), var=14):
    n = fbm(w, h, seed, cells=(64, 32, 16, 8, 4))
    brushed = np.asarray(Image.fromarray((np.random.default_rng(seed).random((h, 1)) * 255).astype(np.uint8)).resize((w, h)), np.float32) / 255
    rgb = np.zeros((h, w, 3), np.float32) + np.array(base, np.float32)
    rgb += ((n - 0.5) * var * 2 + (brushed - 0.5) * 6)[..., None]
    return rgb


def bevel(rgb, x0, y0, x1, y1, hi=(120, 124, 118), lo=(12, 12, 12), t=2):
    rgb[y0:y0 + t, x0:x1] = hi
    rgb[y0:y1, x0:x0 + t] = hi
    rgb[y1 - t:y1, x0:x1] = lo
    rgb[y0:y1, x1 - t:x1] = lo


def frame():
    S, B = 256, 40
    rgb = metal(S, S, 11)
    a = np.full((S, S), 255, np.float32)
    # dark glass centre
    rgb[B:S - B, B:S - B] = np.array((14, 16, 18), np.float32) + (fbm(S - 2 * B, S - 2 * B, 5)[..., None] - 0.5) * 8
    a[B:S - B, B:S - B] = 235
    bevel(rgb, 0, 0, S, S, t=2)
    bevel(rgb, B - 4, B - 4, S - B + 4, S - B + 4, hi=(10, 10, 10), lo=(110, 112, 106), t=2)
    # amber hazard rule along the inner edge
    for o in (8, S - 10):
        rgb[o:o + 2, 16:S - 16] = (190, 138, 52)
        rgb[16:S - 16, o:o + 2] = (190, 138, 52)
    # corner rivets and chamfered dark corners
    im = Image.fromarray(np.clip(rgb, 0, 255).astype(np.uint8))
    d = ImageDraw.Draw(im)
    for cx, cy in ((22, 22), (S - 22, 22), (22, S - 22), (S - 22, S - 22)):
        d.ellipse([cx - 4, cy - 4, cx + 4, cy + 4], fill=(96, 98, 94), outline=(10, 10, 10))
        d.ellipse([cx - 2, cy - 3, cx + 1, cy], fill=(170, 170, 160))
    out = im.convert("RGBA")
    out.putalpha(Image.fromarray(a.astype(np.uint8)))
    # chamfer the outer corners
    m = Image.new("L", (S, S), 255)
    md = ImageDraw.Draw(m)
    for pts in (((0, 0), (10, 0), (0, 10)), ((S, 0), (S - 10, 0), (S, 10)), ((0, S), (10, S), (0, S - 10)), ((S, S), (S - 10, S), (S, S - 10))):
        md.polygon(pts, fill=0)
    alpha = np.minimum(np.asarray(out.getchannel("A")), np.asarray(m))
    out.putalpha(Image.fromarray(alpha))
    save(out, "gfx/interface/superevent/mvlv_frame.dds")


def plate():
    W, H = 620, 44
    rgb = metal(W, H, 21, base=(30, 30, 32))
    g = np.linspace(1.15, 0.8, H)[:, None, None]
    rgb *= g
    rgb[:, :, 0] += 18  # faint red cast: alert plate
    bevel(rgb, 0, 0, W, H)
    rgb[4:6, 50:W - 50] = (150, 60, 48)
    rgb[H - 7:H - 5, 50:W - 50] = (150, 60, 48)
    a = np.full((H, W), 240, np.uint8)
    im = Image.fromarray(np.clip(rgb, 0, 255).astype(np.uint8)).convert("RGBA")
    im.putalpha(Image.fromarray(a))
    save(im, "gfx/interface/superevent/mvlv_title_plate.dds")


def button():
    W, H = 180, 40
    frames = []
    for i, (base, rule) in enumerate((((44, 46, 46), (150, 110, 46)), ((60, 62, 60), (214, 158, 58)), ((26, 28, 28), (120, 90, 40)))):
        rgb = metal(W, H, 31 + i, base=base, var=8)
        if i == 2:
            bevel(rgb, 0, 0, W, H, hi=(10, 10, 10), lo=(100, 100, 96))
        else:
            bevel(rgb, 0, 0, W, H)
        rgb[H - 6:H - 4, 10:W - 10] = rule
        frames.append(rgb)
    rgb = np.concatenate(frames, axis=1)
    im = Image.fromarray(np.clip(rgb, 0, 255).astype(np.uint8)).convert("RGBA")
    save(im, "gfx/interface/superevent/mvlv_button.dds")


def icon(draw_fn, rel, bg=(52, 40, 58)):
    S = 128
    im = Image.new("RGBA", (S, S), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.rounded_rectangle([4, 4, S - 5, S - 5], 18, fill=bg + (255,), outline=(14, 12, 16, 255), width=6)
    draw_fn(im, d, S)
    save(im.resize((32, 32), Image.LANCZOS), rel)


def gravity(im, d, S):
    c = S / 2
    for r, col in ((40, (200, 150, 255)), (28, (170, 120, 240)), (16, (140, 100, 220))):
        d.ellipse([c - r * 1.3, c - r * 0.55, c + r * 1.3, c + r * 0.55], outline=col + (255,), width=6)
    d.ellipse([c - 11, c - 11, c + 11, c + 11], fill=(12, 6, 18, 255), outline=(230, 200, 255, 255), width=4)


def blast(im, d, S):
    c = S / 2
    pts = []
    import math
    for i in range(16):
        r = 46 if i % 2 == 0 else 22
        a = i * math.pi / 8
        pts.append((c + r * math.cos(a), c + r * math.sin(a)))
    d.polygon(pts, fill=(230, 150, 60, 255), outline=(20, 12, 8, 255))
    d.ellipse([c - 14, c - 14, c + 14, c + 14], fill=(255, 230, 170, 255))


if __name__ == "__main__":
    frame()
    plate()
    button()
    icon(gravity, "gfx/interface/state_modifiers/mvlv_gravity_anomaly.dds")
    icon(blast, "gfx/interface/state_modifiers/mvlv_strait_blast.dds", bg=(60, 40, 32))
