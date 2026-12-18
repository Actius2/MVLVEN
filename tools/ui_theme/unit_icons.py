"""Rebuild every unit / division counter icon in one consistent style.

Each icon is 'silhouette | label plate':
  * silhouette: the original icon's cut-out shape, re-rendered flat in a faction colour
    (UN steel for humans, muted flesh-red for BETA) with its original shading kept
    as relief and a dark outline, so photo cut-outs and vector silhouettes match.
  * label plate: a gunmetal plate from the theme with either a text code
    (TSF, ASA, TSA, XG, BETA classes) or the original NATO glyph redrawn in light ink.

Run from the repo root:  python tools/ui_theme/unit_icons.py [--preview out.png]
"""
import io, os, subprocess, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from materials import GUNMETAL, GUNMETAL_D, STEEL, STEEL_HI, INK, AMBER, plate
import emblems
import glyphs  # noqa: F401  (registers the g_* symbols)

SOURCE_REV = "87ea154"
LARGE, SMALL = "gfx/interface/counters/divisions_large/", "gfx/interface/counters/divisions_small/"
FONT = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"

HUMAN = np.array([150, 158, 142], np.float32)   # UN steel-olive
BETA = np.array([158, 78, 66], np.float32)       # muted flesh red
SPECIAL = np.array([196, 160, 92], np.float32)   # strategic assets (XG-70)
INKL = np.array([226, 220, 204], np.float32)     # label ink

# file stem -> (faction colour, large label, small label); label None = redraw NATO glyph
ICONS = {
    "tsf_unit_icon": (HUMAN, "TSF", "TSF"),
    "tsf_sub_unit_icon": (HUMAN, "+TSF", "+TSF"),
    "MVLV_tsf_icon": (HUMAN, "TSF", "TSF"),
    "MVLV_tsf_UAV_icon": (HUMAN, "UAV", "UAV"),
    "asa_unit_icon": (HUMAN, "ASA", "ASA"),
    "asa_sub_unit_icon": (HUMAN, "+ASA", "+ASA"),
    "tsa_unit_icon": (HUMAN, "TSA", "TSA"),
    "tsa_sub_unit_icon": (HUMAN, "+TSA", "+TSA"),
    "xg_unit_icon": (SPECIAL, "XG-70", "XG"),
    "unit_mountain_icon": (HUMAN, "JEG", "JEG"),
    "beta_soldier_unit_icon": (BETA, "SOLDIER", "SOL"),
    "beta_warrior_unit_icon": (BETA, "WARRIOR", "WAR"),
    "beta_tank_unit_icon": (BETA, "TANK", "TNK"),
    "beta_grappler_unit_icon": (BETA, "GRAPPLER", "GRP"),
    "beta_destroyer_unit_icon": (BETA, "DESTROYER", "DST"),
    "beta_fort_unit_icon": (BETA, "FORT", "FRT"),
    "beta_srf_unit_icon": (BETA, "FORT-LSR", "F-L"),
    "beta_a_target_unit_icon": (BETA, "A-TARGET", "A-T"),
    "unit_MVLV_combined_arms_battalion_icon": (HUMAN, None, None),
    "unit_medium_tank_icon": (HUMAN, None, None),
    "unit_light_tank_icon": (HUMAN, None, None),
    "unit_art_icon": (HUMAN, None, None),
    "unit_rocket_art_icon": (HUMAN, None, None),
    "unit_marine_icon": (HUMAN, None, None),
    "support_unit_art_icon": (HUMAN, None, None),
    "support_unit_rocket_art_icon": (HUMAN, None, None),
    "support_unit_armored_recon_icon": (HUMAN, None, None),
}
# Two emblem sets. GLYPHS (default): simple symbols from glyphs.py. FIGURES: drawings of the
# units from emblems.py (build with --style figures). Icons not listed keep their original
# cut-out silhouette (the standard TSF battalion).
GLYPHS = {
    "tsf_sub_unit_icon": "g_shield_plus", "tsf_sf_unit_icon": "g_bolt", "MVLV_tsf_UAV_icon": "g_uav",
    "asa_unit_icon": "g_anchor", "asa_sub_unit_icon": "g_waves_plus", "tsa_unit_icon": "g_crosshair",
    "tsa_sub_unit_icon": "g_crate", "xg_unit_icon": "g_star", "unit_mountain_icon": "g_crown",
    "unit_marine_icon": "dagger_wings", "unit_MVLV_combined_arms_battalion_icon": "g_crossed_swords",
    "unit_medium_tank_icon": "g_track", "unit_light_tank_icon": "g_rotor", "unit_art_icon": "g_shell",
    "unit_rocket_art_icon": "g_rockets", "support_unit_art_icon": "g_two_shells",
    "support_unit_rocket_art_icon": "g_rocket", "support_unit_armored_recon_icon": "g_eye",
    "beta_soldier_unit_icon": "g_jaws", "beta_warrior_unit_icon": "g_claw",
    "beta_tank_unit_icon": "g_maw", "beta_grappler_unit_icon": "g_pincer",
    "beta_destroyer_unit_icon": "g_shield_crack", "beta_fort_unit_icon": "g_stinger",
    "beta_srf_unit_icon": "g_eye_rays", "beta_a_target_unit_icon": "g_hive",
}
FIGURES = {
    "tsf_sub_unit_icon": "tsf_support", "tsf_sf_unit_icon": "tsf_blade", "MVLV_tsf_UAV_icon": "uav",
    "asa_unit_icon": "asa", "asa_sub_unit_icon": "landing_craft", "tsa_unit_icon": "tsa",
    "tsa_sub_unit_icon": "tsa_carrier", "xg_unit_icon": "xg70", "unit_mountain_icon": "royal_guard",
    "unit_marine_icon": "dagger_wings", "unit_MVLV_combined_arms_battalion_icon": "ifv",
    "unit_medium_tank_icon": "mbt", "unit_light_tank_icon": "attack_heli", "unit_art_icon": "sp_howitzer",
    "unit_rocket_art_icon": "mlrs", "support_unit_art_icon": "towed_gun",
    "support_unit_rocket_art_icon": "rocket_truck", "support_unit_armored_recon_icon": "scout_heli",
    "beta_soldier_unit_icon": "beta_soldier", "beta_warrior_unit_icon": "beta_warrior",
    "beta_tank_unit_icon": "beta_tank", "beta_grappler_unit_icon": "beta_grappler",
    "beta_destroyer_unit_icon": "beta_destroyer", "beta_fort_unit_icon": "beta_fort",
    "beta_srf_unit_icon": "beta_heavy_laser", "beta_a_target_unit_icon": "beta_hive",
}

# small on-map icons whose stem differs from the large one
SMALL_MAP = {
    "onmap_tsf_unit_icon": "tsf_unit_icon", "onmap_MVLV_tsf_UAV_icon": "MVLV_tsf_UAV_icon",
    "onmap_asa_unit_icon": "asa_unit_icon", "onmap_tsa_unit_icon": "tsa_unit_icon", "onmap_xg_unit_icon": "xg_unit_icon",
    "onmap_unit_mountain_icon": "unit_mountain_icon", "onmap_unit_marine_icon": "unit_marine_icon",
    "onmap_unit_MVLV_combined_arms_battalion_icon": "unit_MVLV_combined_arms_battalion_icon",
    "onmap_unit_medium_tank_icon": "unit_medium_tank_icon", "onmap_unit_light_tank_icon": "unit_light_tank_icon",
    "onmap_unit_art_icon": "unit_art_icon", "onmap_unit_rocket_artillery_icon": "unit_rocket_art_icon",
    **{f"onmap_beta_{n}_unit_icon": f"beta_{n}_unit_icon" for n in
       ("soldier", "warrior", "tank", "grappler", "destroyer", "fort", "srf", "a_target")},
}
# icons whose small silhouette was wrong (e.g. artillery drawn as a tank): rebuild from the large art
SMALL_FROM_LARGE = {"onmap_unit_art_icon"}
# new files
NEW = {
    "tsf_sf_unit_icon": ("tsf_unit_icon", HUMAN, "SF-TSF", "SF"),
}


EMBLEM = GLYPHS


def original(path):
    try:
        return Image.open(io.BytesIO(subprocess.run(["git", "show", f"{SOURCE_REV}:{path}"], capture_output=True, check=True).stdout)).convert("RGBA")
    except subprocess.CalledProcessError:
        return Image.open(path).convert("RGBA")


def silhouette(region, colour):
    a = np.asarray(region).astype(np.float32)
    alpha = a[..., 3]
    L = a[..., :3] @ np.array([0.299, 0.587, 0.114], np.float32)
    m = alpha > 20
    if m.any():
        lo, hi = np.percentile(L[m], 5), np.percentile(L[m], 95)
        rel = np.clip((L - lo) / max(hi - lo, 1), 0, 1)
    else:
        rel = np.zeros_like(L)
    rgb = colour[None, None, :] * (0.55 + 0.6 * rel[..., None])
    # dark outline around the shape
    mask = Image.fromarray((alpha > 60).astype(np.uint8) * 255)
    grown = np.asarray(mask.filter(ImageFilter.MaxFilter(3))).astype(np.float32)
    out_a = np.maximum(alpha, grown * 0.85)
    edge = (grown > 0) & (alpha < 60)
    rgb[edge] = INK
    return Image.fromarray(np.dstack([np.clip(rgb, 0, 255), out_a]).astype(np.uint8), "RGBA")


def plate_box(w, h, x0, y0, x1, y1, small=False):
    rgb = np.zeros((h, w, 3), np.float32); a = np.zeros((h, w), np.float32)
    p = plate(h, w, GUNMETAL * 1.05, 7, mottle=0.08)
    rgb[y0:y1, x0:x1] = p[y0:y1, x0:x1]; a[y0:y1, x0:x1] = 255
    if not small:
        rgb[y0 + 1, x0 + 1:x1 - 1] = STEEL; rgb[y1 - 2, x0 + 1:x1 - 1] = GUNMETAL_D
        rgb[y1 - 3, x0 + 3:x0 + 10] = AMBER
    rgb[y0, x0:x1] = INK; rgb[y1 - 1, x0:x1] = INK; rgb[y0:y1, x0] = INK; rgb[y0:y1, x1 - 1] = INK
    return rgb, a


def draw_text(rgb, box, text, small=False):
    x0, y0, x1, y1 = box
    w, h = x1 - x0 - (2 if small else 6), y1 - y0 - (2 if small else 6)
    S = 4
    size = h * S
    font = ImageFont.truetype(FONT, size)
    while True:
        bb = font.getbbox(text)
        tw, th = bb[2] - bb[0], bb[3] - bb[1]
        if tw <= w * S * 1.15 and th <= h * S or size < 8:
            break
        size -= 2; font = ImageFont.truetype(FONT, size)
    im = Image.new("L", (tw + 8, th + 8), 0)
    ImageDraw.Draw(im).text((4 - bb[0], 4 - bb[1]), text, fill=255, font=font)
    tw2 = min(w, max(1, round((tw + 8) / S)))  # horizontal squeeze if needed
    im = im.resize((tw2, max(1, round((th + 8) / S))), Image.LANCZOS)
    m = np.asarray(im).astype(np.float32)[..., None] / 255
    ox = x0 + (x1 - x0 - m.shape[1]) // 2; oy = y0 + (y1 - y0 - m.shape[0]) // 2
    sub = rgb[oy:oy + m.shape[0], ox:ox + m.shape[1]]
    rgb[oy:oy + m.shape[0], ox:ox + m.shape[1]] = sub * (1 - m[:sub.shape[0], :sub.shape[1]]) + INKL * m[:sub.shape[0], :sub.shape[1]]


def nato_glyph(rgb, src_right, box, small=False):
    """Copy the dark NATO symbol strokes from the original plate, inverted to light ink."""
    a = np.asarray(src_right).astype(np.float32)
    L = a[..., :3] @ np.array([0.299, 0.587, 0.114], np.float32)
    x0, y0, x1, y1 = box
    ink = (L < 70) & (a[..., 3] > 128)
    pad = 2 if small else 5
    ink[:y0 + pad, :] = False; ink[y1 - pad:, :] = False; ink[:, :x0 + pad] = False; ink[:, x1 - pad:] = False
    col = AMBER * 0.95 if False else INKL
    rgb[ink] = col


def find_box(right):
    a = np.asarray(right)[..., 3] > 128
    ys, xs = np.nonzero(a)
    return xs.min(), ys.min(), xs.max() + 1, ys.max() + 1


def build_icon(src, colour, label, small=False, sil_src=None, emblem=None):
    W, H = src.size
    half = W // 2
    left = (sil_src or src).crop((0, 0, half, H)) if sil_src is None else sil_src
    right = src.crop((half, 0, W, H))
    box = find_box(right)
    rgb, a = plate_box(half, H, *box, small=small)
    if label is None:
        nato_glyph(rgb, right, box, small)
    else:
        draw_text(rgb, box, label, small)
    out = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    if emblem:
        # Large counters: keep the symbol inside a 62x28 box. Some lists (army/division list)
        # draw this frame larger than the row, so a full-height symbol spills into the
        # rows above and below. Map icons (12px) use the full height.
        pad = 1.0 if small else 7.0
        out.alpha_composite(emblems.render(emblem, colour, half, H, pad=pad), (0, 0))
    else:
        out.alpha_composite(silhouette(left, colour), (0, 0))
    out.alpha_composite(Image.fromarray(np.dstack([rgb, a]).round().astype(np.uint8), "RGBA"), (half, 0))
    return out


def jobs():
    for stem, (col, lab, _) in ICONS.items():
        yield LARGE + stem + ".dds", LARGE + stem + ".dds", col, lab, False, None, EMBLEM.get(stem)
    for small, big in SMALL_MAP.items():
        col, _, lab = ICONS[big]
        sil = None
        if small in SMALL_FROM_LARGE:
            b = original(LARGE + big + ".dds").crop((0, 0, 76, 42))
            bb = b.getbbox(); b = b.crop(bb); s = min(28 / b.width, 12 / b.height)
            sil = Image.new("RGBA", (30, 12)); r = b.resize((max(1, int(b.width * s)), max(1, int(b.height * s))), Image.LANCZOS)
            sil.alpha_composite(r, ((30 - r.width) // 2, (12 - r.height) // 2))
        yield SMALL + small + ".dds", SMALL + small + ".dds", col, lab, True, sil, EMBLEM.get(big)
    for stem, (base, col, lab_l, lab_s) in NEW.items():
        yield LARGE + stem + ".dds", LARGE + base + ".dds", col, lab_l, False, None, EMBLEM.get(stem)
        yield SMALL + "onmap_" + stem + ".dds", SMALL + "onmap_" + base + ".dds", col, lab_s, True, None, EMBLEM.get(stem)


def main(argv):
    global EMBLEM
    EMBLEM = GLYPHS
    if argv[:2] == ["--style", "figures"]:
        EMBLEM, argv = FIGURES, argv[2:]
    built = []
    for out, src_path, col, lab, small, sil, emb in jobs():
        src = original(src_path)
        built.append((out, src, build_icon(src, col, lab, small, sil, emb)))
    if argv[:1] == ["--preview"]:
        rows = len(built)
        sheet = Image.new("RGBA", (2 * 340, ((rows + 1) // 2) * 60), (30, 31, 31, 255))
        for i, (out, src, new) in enumerate(built):
            s = 2 if src.height > 20 else 4
            x = (i % 2) * 340; y = (i // 2) * 60
            sheet.alpha_composite(src.resize((src.width * s // (2 if s == 4 else 2), src.height * s // 2)), (x + 4, y + 6))
            sheet.alpha_composite(new.resize((new.width * s // 2, new.height * s // 2)), (x + 170, y + 6))
        sheet.save(argv[1])
        return
    for out, src, new in built:
        new.save(out)
    print("built", len(built), "icons")


if __name__ == "__main__":
    main(sys.argv[1:])
