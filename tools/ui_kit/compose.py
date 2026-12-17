"""Build vanilla-named UI textures out of the mod's own blue UI pieces.

Instead of recolouring vanilla art, every texture listed in SPEC is assembled from
existing modded elements (9-slice scaled, transposed or combined):

  FRAME_1B     gfx/interface/tiles/tiled_window_1b_border.dds   blue bezel, screws, carbon panel
  FRAME_2B     gfx/interface/tiles/tiled_window_2b_border.dds   blue bezel, navy scan-line panel
  FRAME_SCROLL gfx/interface/tiles/tiled_window_1_scrollbar.dds flat blue frame with scrollbar slots
  PANEL        gfx/interface/tiles/tiled_plain_bg.dds           flat navy panel
  BUTTON       gfx/interface/button_221x34.dds                  flat blue button

Run from the repo root:  python tools/ui_kit/compose.py [--preview out.png]
Textures not covered here are handled by ui_kit.py (palette re-skin).
"""
import io, os, subprocess, sys
import numpy as np
from PIL import Image, ImageEnhance

SOURCE_REV = "87ea154"  # last commit with the original (vanilla-style) art, for previews
PIECES = {
    "FRAME_1B": "gfx/interface/tiles/tiled_window_1b_border.dds",
    "FRAME_2B": "gfx/interface/tiles/tiled_window_2b_border.dds",
    "FRAME_SCROLL": "gfx/interface/tiles/tiled_window_1_scrollbar.dds",
    "PANEL": "gfx/interface/tiles/tiled_plain_bg.dds",
    "BUTTON": "gfx/interface/button_221x34.dds",
}
# How many source pixels form each piece's corner (kept unstretched).
CORNER = {"FRAME_1B": 24, "FRAME_2B": 24, "FRAME_SCROLL": 24, "PANEL": 20, "BUTTON": 8}


def piece(name):
    return Image.open(PIECES[name]).convert("RGBA")


def nine_slice(src, corner, size, scale=1.0):
    """Resize src to size, keeping corners of `corner` source px (scaled by `scale`) intact."""
    if scale != 1.0:
        src = src.resize((max(1, round(src.width * scale)), max(1, round(src.height * scale))), Image.LANCZOS)
        corner = max(1, round(corner * scale))
    W, H = size
    c = min(corner, W // 2, H // 2, src.width // 2, src.height // 2)
    sw, sh = src.size
    out = Image.new("RGBA", size, (0, 0, 0, 0))
    xs = [(0, c, 0, c), (c, sw - c, c, W - c), (sw - c, sw, W - c, W)]
    ys = [(0, c, 0, c), (c, sh - c, c, H - c), (sh - c, sh, H - c, H)]
    for sx0, sx1, dx0, dx1 in xs:
        for sy0, sy1, dy0, dy1 in ys:
            if dx1 > dx0 and dy1 > dy0 and sx1 > sx0 and sy1 > sy0:
                out.paste(src.crop((sx0, sy0, sx1, sy1)).resize((dx1 - dx0, dy1 - dy0), Image.LANCZOS), (dx0, dy0))
    return out


def frame(name, size, scale=1.0):
    return nine_slice(piece(name), CORNER[name], size, scale)


def scroll_both(size):
    """Frame with slots down the right and along the bottom (vanilla tiled_window_2_scrollbars)."""
    out = frame("FRAME_SCROLL", size)
    t = out.transpose(Image.TRANSPOSE)
    W, H = size
    band = H - 26
    out.paste(t.crop((0, band, W - 26, H)), (0, band))
    return out


def with_close_box(size):
    """FRAME_1B with a small slot in the top-right corner for the close button."""
    out = frame("FRAME_1B", size)
    slot = piece("FRAME_SCROLL").crop((166, 12, 188, 30))  # top scrollbar slot with its rim
    box = nine_slice(slot, 4, (40, 40))
    out.alpha_composite(box, (size[0] - 50, 8))
    return out


def button(size, frames=1, scale=None):
    W, H = size
    fw = W // frames
    src = piece("BUTTON")
    s = scale if scale else min(1.0, H / src.height)
    out = Image.new("RGBA", size, (0, 0, 0, 0))
    for i in range(frames):
        b = nine_slice(src, CORNER["BUTTON"], (fw, H), s)
        if i == 1:  # second frame = hover/selected: brighter
            b = ImageEnhance.Brightness(b).enhance(1.35)
        out.alpha_composite(b, (i * fw, 0))
    return out


T = "gfx/interface/tiles/"
SPEC = {
    T + "tiled_window2_1b_border.dds": lambda s: frame("FRAME_2B", s),
    T + "tiled_window2_2b_border.dds": lambda s: frame("FRAME_2B", s),
    T + "tiled_special_cut_bg.dds": lambda s: frame("FRAME_2B", s),
    T + "tiled_paper_bg2.dds": lambda s: frame("FRAME_2B", s),
    T + "tiled_window_1b_thin_border.dds": lambda s: frame("FRAME_1B", s),
    T + "tiled_window_thin_border.dds": lambda s: frame("FRAME_1B", s),
    T + "tiled_window_thin_border2.dds": lambda s: frame("FRAME_2B", s),
    T + "tiled_bg_1_scrollbar.dds": lambda s: frame("FRAME_SCROLL", s),
    T + "tiled_window_2_scrollbars.dds": scroll_both,
    T + "tiled_window_w_close.dds": with_close_box,
    T + "tiled_window_small.dds": lambda s: frame("FRAME_1B", s, 0.5),
    T + "tiles_dialog.dds": lambda s: frame("FRAME_1B", s, 0.5),
    T + "tiled_window_small_small.dds": lambda s: frame("FRAME_1B", s, 0.25),
    T + "tiled_decisions_bg_small.dds": lambda s: frame("FRAME_2B", s, 0.33),
    T + "tiled_plain_bg_small.dds": lambda s: frame("PANEL", s, 0.33),
    T + "tiling_sort_button.dds": lambda s: button(s),
    T + "tiling_sort_button_2frames.dds": lambda s: button(s, 2),
    "gfx/interface/AC_button_background.dds": lambda s: button(s),
    "gfx/interface/AC_repair_assist_button.dds": lambda s: button(s, 2),
    "gfx/interface/AC_factory_amount_button2.dds": lambda s: button(s),
}


def original(path):
    try:
        return Image.open(io.BytesIO(subprocess.run(["git", "show", f"{SOURCE_REV}:{path}"], capture_output=True, check=True).stdout))
    except subprocess.CalledProcessError:
        return Image.open(path)


def main(argv):
    if argv[:1] == ["--preview"]:
        cell = 200
        items = list(SPEC.items())
        sheet = Image.new("RGBA", (cell * 2 * 4, ((len(items) + 3) // 4) * cell), (45, 45, 48, 255))
        for i, (path, make) in enumerate(items):
            o = original(path).convert("RGBA")
            for j, im in enumerate((o, make(o.size))):
                s = min((cell - 8) / im.width, (cell - 8) / im.height, 3)
                im = im.resize((max(1, int(im.width * s)), max(1, int(im.height * s))))
                sheet.alpha_composite(im, ((i % 4) * cell * 2 + j * cell + 4, (i // 4) * cell + 4))
        sheet.save(argv[1])
        return
    for path, make in SPEC.items():
        size = original(path).size
        make(size).save(path)
        print("composed", path, size)


if __name__ == "__main__":
    main(sys.argv[1:])
