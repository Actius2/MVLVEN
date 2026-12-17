"""MVLVEN UI kit: re-skins vanilla grey/brown UI chrome with the mod's own blue palette.

The palette is sampled from the mod's existing blue elements
(gfx/interface/tiles/tiled_window_1b_border.dds, tiled_window_1_scrollbar.dds,
tiled_window_2b_border.dds and the topbar). Each source texture is split by
brightness into two layers and each layer is gradient-mapped onto a ramp:

  * frame layer  (bright metal: bezels, rims, screws, slot dividers) -> BEZEL ramp
  * panel layer  (dark interiors, slots, carbon mesh)                -> PANEL ramp

Shading, scratches, screws and alpha are kept, so 9-slice geometry is unchanged.

Usage (from the repo root):
  python tools/ui_kit/ui_kit.py                 # re-skin every texture in targets.txt
  python tools/ui_kit/ui_kit.py path/to/a.dds   # re-skin specific textures
  python tools/ui_kit/ui_kit.py --preview out.png

Sources are read from git revision SOURCE_REV (the last commit with the vanilla
art), so the tool can be re-run safely after tweaking the palette.
Requires Pillow and numpy.
"""
import io, os, subprocess, sys
import numpy as np
from PIL import Image, ImageFilter

SOURCE_REV = "87ea154"
HERE = os.path.dirname(os.path.abspath(__file__))

# --- palette (RGB), sampled from the mod's blue UI -------------------------
FRAME_THRESHOLD = 36  # luminance around which a pixel counts as "frame metal"
BAND = 9  # width of the soft transition between panel and frame
BEZEL_RAMP = [  # (source luminance, colour)
    (36, (18, 60, 98)),
    (60, (23, 76, 122)),
    (90, (30, 100, 160)),
    (140, (42, 130, 204)),
    (200, (46, 161, 255)),
    (255, (205, 232, 255)),
]
SMOOTH = 0.5  # 0..1, how much vanilla scratch/noise is flattened on frame metal
PANEL_RAMP = [
    (0, (0, 0, 0)),
    (12, (3, 10, 17)),
    (24, (7, 24, 40)),
    (35, (10, 34, 56)),
]
KEEP_SATURATED = 0.35  # pixels more saturated than this keep their hue (icons, lamps)


def _ramp(lum, ramp):
    xs = np.array([p[0] for p in ramp], dtype=np.float32)
    cols = np.array([p[1] for p in ramp], dtype=np.float32)
    return np.stack([np.interp(lum, xs, cols[:, c]) for c in range(3)], -1)


def reskin(im):
    a = np.asarray(im.convert("RGBA")).astype(np.float32)
    rgb, alpha = a[..., :3], a[..., 3:]
    lum = rgb @ np.array([0.299, 0.587, 0.114], dtype=np.float32)
    mx, mn = rgb.max(-1), rgb.min(-1)
    sat = np.where(mx > 0, (mx - mn) / np.maximum(mx, 1), 0)
    blur = np.asarray(Image.fromarray(lum.clip(0, 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(1.5))).astype(np.float32)
    flum = lum * (1 - SMOOTH) + blur * SMOOTH
    # soft split between the two layers so textured panels don't turn blotchy
    t = np.clip((flum - (FRAME_THRESHOLD - BAND)) / (2 * BAND), 0, 1)
    w = (t * t * (3 - 2 * t))[..., None]
    out = _ramp(np.maximum(flum, FRAME_THRESHOLD), BEZEL_RAMP) * w + _ramp(lum, PANEL_RAMP) * (1 - w)
    keep = (sat > KEEP_SATURATED) & (mx > 60)
    out = np.where(keep[..., None], rgb, out)
    return Image.fromarray(np.concatenate([out, alpha], -1).round().clip(0, 255).astype(np.uint8), "RGBA")


def load_source(path):
    try:
        data = subprocess.run(["git", "show", f"{SOURCE_REV}:{path}"], capture_output=True, check=True).stdout
        return Image.open(io.BytesIO(data))
    except subprocess.CalledProcessError:
        return Image.open(path)


def targets():
    with open(os.path.join(HERE, "targets.txt")) as f:
        return [l.strip() for l in f if l.strip() and not l.startswith("#")]


def main(argv):
    if argv[:1] == ["--preview"]:
        out = argv[1]
        ts = targets()
        cell = 200
        sheet = Image.new("RGBA", (cell * 2 * 4, ((len(ts) + 3) // 4) * cell), (45, 45, 48, 255))
        for i, t in enumerate(ts):
            src = load_source(t).convert("RGBA")
            for j, im in enumerate((src, reskin(src))):
                s = min((cell - 8) / im.width, (cell - 8) / im.height, 3)
                im = im.resize((max(1, int(im.width * s)), max(1, int(im.height * s))))
                sheet.alpha_composite(im, ((i % 4) * cell * 2 + j * cell + 4, (i // 4) * cell + 4))
        sheet.save(out)
        return
    for t in argv or targets():
        reskin(load_source(t)).save(t)  # Pillow writes uncompressed A8R8G8B8 DDS
        print("reskinned", t)


if __name__ == "__main__":
    main(sys.argv[1:])
