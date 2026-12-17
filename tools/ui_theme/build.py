"""Build the MVLVEN 'desolate' UI theme.

Two kinds of recipe, both driven by the palette and materials in materials.py:

* GENERATED - drawn completely from scratch by components.py (windows, panels,
  buttons, bars, tech/focus state tiles, research animations).
* REMATERIAL - for art whose layout the game depends on (topbar, state view,
  pop-ups, tabs with icons): the original's shapes are kept, but every pixel is
  re-rendered in the theme palette with the theme's worn-metal grain. Blues become
  gunmetal, golds become signal amber, greens become CRT green, parchment becomes
  recycled field-report paper.

Run from the repo root:
  python tools/ui_theme/build.py              # write every texture
  python tools/ui_theme/build.py --preview p.png
Sources are read from git revision SOURCE_REV so the build is repeatable.
"""
import io, os, subprocess, sys, zlib
import numpy as np
from PIL import Image, ImageFilter

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from materials import *
from components import *

SOURCE_REV = "87ea154"


def original(path):
    try:
        data = subprocess.run(["git", "show", f"{SOURCE_REV}:{path}"], capture_output=True, check=True).stdout
        return Image.open(io.BytesIO(data)).convert("RGBA")
    except subprocess.CalledProcessError:
        return Image.open(path).convert("RGBA")


# ------------------------------------------------------------------ rematerial
NEUTRAL = [(0, INK), (22, VOID), (45, GUNMETAL_D), (75, GUNMETAL), (120, STEEL), (185, STEEL_HI), (255, np.array([214, 210, 198], np.float32))]
PAPER_R = [(100, PAPER * 0.55), (170, PAPER * 0.85), (255, PAPER * 1.08)]
AMBER_R = [(0, INK), (60, AMBER_D * 0.6), (130, AMBER_D), (200, AMBER), (255, np.array([240, 200, 120], np.float32))]
CRT_R = [(0, INK), (60, CRT * 0.35), (140, CRT * 0.7), (255, CRT * 1.3)]
RED_R = [(0, INK), (80, RED * 0.6), (180, RED), (255, RED * 1.4)]


def ramp(L, pts):
    xs = np.array([p[0] for p in pts], np.float32)
    cs = np.array([p[1] for p in pts], np.float32)
    return np.stack([np.interp(L, xs, cs[:, c]) for c in range(3)], -1)


def rematerial(im, seed=11, red_ramp=None):
    a = np.asarray(im).astype(np.float32)
    rgb, al = a[..., :3], a[..., 3]
    L = rgb @ np.array([0.299, 0.587, 0.114], np.float32)
    mx, mn = rgb.max(-1), rgb.min(-1)
    sat = np.where(mx > 0, (mx - mn) / np.maximum(mx, 1), 0)
    r, g, b = rgb[..., 0], rgb[..., 1], rgb[..., 2]
    d = np.maximum(mx - mn, 1e-6)
    hue = (np.where(mx == r, ((g - b) / d) % 6, np.where(mx == g, (b - r) / d + 2, (r - g) / d + 4)) * 60)
    colourful = (sat > 0.30) & (mx > 40)
    paper = (hue > 25) & (hue < 60) & (sat > 0.15) & (sat < 0.55) & (L > 135)
    amber = colourful & (hue >= 25) & (hue < 70) & ~paper
    green = colourful & (hue >= 70) & (hue < 170)
    red = colourful & ((hue >= 330) | (hue < 25))
    out = ramp(L, NEUTRAL)
    out = np.where(paper[..., None], ramp(L, PAPER_R), out)
    out = np.where(amber[..., None], ramp(L, AMBER_R), out)
    out = np.where(green[..., None], ramp(L, CRT_R), out)
    out = np.where(red[..., None], ramp(L, red_ramp if red_ramp is not None else RED_R), out)
    h, w = L.shape
    tex = plate(h, w, np.array([100, 100, 100], np.float32), seed) / 100  # ~1.0 +- wear
    out = out * tex
    return to_image(np.clip(out, 0, 255), al)


# ------------------------------------------------------------------ recipes
T, I, TT, TB = "gfx/interface/tiles/", "gfx/interface/", "gfx/interface/techtree/", "gfx/interface/topbar/"
RS = [(167, 14, 183, 31), (167, 33, 183, 151), (167, 153, 183, 166)]        # right scrollbar slots (192px window)
BS = [(14, 167, 31, 183), (33, 167, 151, 183), (153, 167, 166, 183)]        # bottom scrollbar slots


def win(**kw):
    return lambda w, h: window(w, h, **kw)


def strip(states):
    return lambda w, h: button_strip(w, h, states)


def tile(state):
    return lambda w, h: state_tile(w, h, state)


def frames(fn, n, vertical=False):
    def make(w, h):
        out = Image.new("RGBA", (w, h), (0, 0, 0, 0))
        for i in range(n):
            if vertical:
                out.alpha_composite(fn(w, h // n, i), (0, i * (h // n)))
            else:
                out.alpha_composite(fn(w // n, h, i), (i * (w // n), 0))
        return out
    return make


def pulse(state_base):
    """Animated 'researching' strip: an amber sweep across the tile."""
    def f(w, h, i):
        im = np.asarray(state_tile(w, h, state_base)).astype(np.float32)
        x = np.arange(w)
        centre = (i + 0.5) / 9 * (w + 40) - 20
        glow = np.exp(-((x - centre) / (w * 0.12)) ** 2)[None, :, None]
        im[..., :3] = np.clip(im[..., :3] + glow * AMBER * 0.35, 0, 255)
        return Image.fromarray(im.astype(np.uint8), "RGBA")
    return f


def glow_frame(w, h):
    rgb, a = np.zeros((h, w, 3), np.float32), np.zeros((h, w), np.float32)
    yy, xx = np.mgrid[0:h, 0:w]
    dist = np.minimum.reduce([xx, yy, w - 1 - xx, h - 1 - yy]).astype(np.float32)
    a[:] = np.clip(255 * np.exp(-dist / 5) , 0, 255)
    rgb[:] = AMBER
    return to_image(rgb, a)


def corner_brackets(w, h):
    rgb, a = np.zeros((h, w, 3), np.float32), np.zeros((h, w), np.float32)
    L = min(w, h) // 6
    p = plate(h, w, STEEL * 0.9, 21)
    for (x0, y0, sx, sy) in ((4, 4, 1, 1), (w - 5, 4, -1, 1), (4, h - 5, 1, -1), (w - 5, h - 5, -1, -1)):
        for t in range(3):
            xs = np.arange(L) * sx + x0
            ys = np.full(L, y0 + t * sy)
            rgb[ys, xs] = p[ys, xs]; a[ys, xs] = 230
            rgb[np.arange(L) * sy + y0, np.full(L, x0 + t * sx)] = p[0, 0]; a[np.arange(L) * sy + y0, np.full(L, x0 + t * sx)] = 230
    return to_image(rgb, a)


def focus_bg(w, h):
    rgb = plate(h, w, GUNMETAL_D * 0.85, 31, mottle=0.14, streaks=0.05)
    yy, xx = np.mgrid[0:h, 0:w]
    grid = ((xx % 64 == 0) | (yy % 64 == 0)).astype(np.float32) * 0.10 + ((xx % 16 == 0) | (yy % 16 == 0)).astype(np.float32) * 0.03
    rgb = rgb * (1 + grid[..., None])
    vig = 1 - 0.25 * (((xx - w / 2) / (w / 2)) ** 2 + ((yy - h / 2) / (h / 2)) ** 2)
    return to_image(rgb * vig[..., None])


def vslot(w, h):
    return to_image(bevel(plate(h, w, VOID, 41), 0, 0, w, h, 1, 0.4, 0.3, inset=True))


GENERATED = {
    # windows / tiles
    T + "tiled_window.dds": win(header=26, accent=True),
    T + "tiled_window_1b_border.dds": win(),
    T + "tiled_window_1b_thin_border.dds": win(border=8, rivets=False),
    T + "tiled_window_1x_border.dds": win(inner="plate"),
    T + "tiled_window_2b_border.dds": win(inner="crt"),
    T + "tiled_window2_1b_border.dds": win(inner="plate"),
    T + "tiled_window2_2b_border.dds": win(inner="plate", accent=True),
    T + "tiled_window2_3b_border.dds": win(inner="plate"),
    T + "tiled_window_thin_border.dds": win(border=8, rivets=False),
    T + "tiled_window_thin_border2.dds": win(border=8, rivets=False, inner="plate"),
    T + "tiled_window_1_scrollbar.dds": win(slots=RS),
    T + "tiled_bg_1_scrollbar.dds": win(inner="plate", slots=RS),
    T + "tiled_window_2_scrollbars.dds": win(slots=RS + BS),
    T + "tiled_window_w_close.dds": win(close_box=(148, 14, 178, 44)),
    T + "tiled_special_cut_bg.dds": win(inner="plate"),
    T + "tiled_window_small.dds": win(border=6, margin=2),
    T + "tiled_window_small_small.dds": win(border=5, margin=1, rivets=False, inner="plate"),
    T + "tiles_dialog.dds": win(border=6, margin=2, inner="plate"),
    T + "tiled_decisions_bg_small.dds": win(border=5, margin=1, rivets=False, inner="plate"),
    T + "tiled_window_small_selectable.dds": frames(lambda w, h, i: window(w, h, border=6, margin=2, accent=(i == 1), inner="plate" if i == 0 else "mesh"), 2),
    T + "tiled_paper_bg.dds": win(inner="paper", border=6, margin=1, rivets=False),
    T + "tiled_paper_w_frame_bg.dds": win(inner="paper", border=10),
    T + "tiled_paper_w_frame_one_border.dds": win(inner="paper", border=10),
    T + "tiled_paper_bg2.dds": win(inner="plate"),
    T + "tiled_plain_bg.dds": lambda w, h: panel(w, h),
    T + "tiled_plain_bg2.dds": lambda w, h: panel(w, h, GUNMETAL),
    I + "tiled_plain_bg2.dds": lambda w, h: panel(w, h, GUNMETAL),
    T + "tiled_plain_bg_small.dds": lambda w, h: panel(w, h, margin=1),
    T + "tiled_bg.dds": lambda w, h: panel(w, h, VOID),
    T + "tiled_mini_dialog.dds": lambda w, h: panel(w, h, GUNMETAL_D, margin=1),
    T + "tiled_mini_dialog_with_header.dds": lambda w, h: window(w, h, border=4, margin=1, rivets=False, header=12, inner="plate"),
    T + "tiled_research_bg.dds": lambda w, h: state_tile(w, h, "researching"),
    T + "tiled_window_1_scrollbar_glow.dds": glow_frame,
    T + "tiled_focus_bg.dds": focus_bg,
    T + "tiled_generic_overlay_bg1.dds": corner_brackets,
    T + "tiled_generic_overlay_bg1_small.dds": corner_brackets,
    T + "tiled_frontend_upper_bar.dds": lambda w, h: bar(w, h),
    T + "tiled_frontend_lower_bar.dds": lambda w, h: bar(w, h),
    T + "tiled_peace_upper_bar.dds": lambda w, h: bar(w, h),
    T + "tiling_sort_button.dds": strip(["normal"]),
    T + "tiling_sort_button_2frames.dds": strip(["normal", "hover"]),
    # buttons, headers, panels
    I + "button_221x34.dds": strip(["normal"]),
    I + "AC_button_background.dds": strip(["normal"]),
    I + "AC_build_button.dds": strip(["hover"]),
    I + "AC_factory_amount_button2.dds": strip(["normal"]),
    I + "AC_repair_assist_button.dds": strip(["normal", "selected"]),
    I + "main_lobby_button.dds": strip(["normal", "hover", "pressed"]),
    I + "header_bg.dds": lambda w, h: bar(w, h),
    I + "header_wide_bg.dds": lambda w, h: bar(w, h),
    I + "macrobuild_header_bg.dds": lambda w, h: bar(w, h),
    I + "generic_header.dds": lambda w, h: bar(w, h),
    I + "generic_header_small.dds": lambda w, h: bar(w, h),
    I + "superevent_text_underlay.dds": lambda w, h: panel(w, h, VOID, border=0),
    I + "scrollbar_vertical_bg.dds": vslot,
    I + "focus_can_start_bg.dds": tile("available"),
    I + "focus_completed_bg.dds": tile("researched"),
    I + "focus_unavailable_bg.dds": tile("unavailable"),
    # tech tree states
    TT + "technology_available_item_bg.dds": tile("available"),
    TT + "technology_researched_item_bg.dds": tile("researched"),
    TT + "technology_unavailable_item_bg.dds": tile("unavailable"),
    TT + "technology_currently_researching_item_bg.dds": tile("researching"),
    TT + "technology_branch_item_bg.dds": tile("branch"),
    TT + "tech_doctrine_available_item_bg.dds": tile("available"),
    TT + "tech_doctrine_researched_item_bg.dds": tile("researched"),
    TT + "tech_landdoctrine_researched_item_bg.dds": tile("researched"),
    TT + "tech_doctrine_unavailable_item_bg.dds": tile("unavailable"),
    TT + "tech_air_doctrine_unavailable_item_bg.dds": tile("unavailable"),
    TT + "tech_doctrine_branch_item_bg.dds": tile("branch"),
    TT + "tech_industry_available_item_bg.dds": tile("available"),
    TT + "tech_industry_unavailable_item_bg.dds": tile("unavailable"),
    TT + "tech_naval_available_item_bg.dds": tile("available"),
    TT + "tech_naval_researched_item_bg.dds": tile("researched"),
    TT + "tech_naval_unavailable_item_bg.dds": tile("unavailable"),
    TT + "tech_naval_currently_researching_item.dds": tile("researching"),
    TT + "subtechnology_available_item_bg.dds": tile("available"),
    TT + "subtechnology_researched_item_bg.dds": tile("researched"),
    TT + "subtechnology_unavailable_item_bg.dds": tile("unavailable"),
    TT + "subtechnology_currently_researching_item_bg.dds": frames(lambda w, h, i: state_tile(w, h, "researching" if i else "available"), 2),
    TT + "researching_anim_strip.dds": frames(pulse("researching"), 9),
    I + "researching_anim_strip.dds": frames(pulse("researching"), 9),
    TT + "tech_doctrine_researching_anim_strip.dds": frames(pulse("researching"), 9),
    TT + "techtree_tabs.dds": frames(lambda w, h, i: button(w, h, "hover" if i else "normal"), 2),
}

REMATERIAL = [
    # layout-bound windows and pop-ups
    T + "tiled_window_bigevent_border.dds",
    I + "AC_building_background.dds", I + "AC_factory_amount_button.dds",
    I + "big_division_designer_popup_bg.dds", I + "big_unit_stats_template_tab_bg.dds",
    I + "bookmark_entry_bg.dds", I + "bottombg1.dds", I + "category_header.dds",
    I + "country_selection_bg.dds", I + "custom_difficulty_slider_bg.dds",
    I + "difficulty_button_civilian.dds", I + "difficulty_button_elite.dds", I + "difficulty_button_recruit.dds",
    I + "difficulty_button_regular.dds", I + "difficulty_button_veteran.dds",
    I + "diplo_action_bottom.dds", I + "diplo_goal_button.dds", I + "diplo_popup_bottom.dds",
    I + "diplo_popup_bottom_large.dds", I + "diplo_popup_header_bg.dds",
    I + "event_option_entry.dds", I + "event_report_bottom_win.dds", I + "event_report_tileable_midsection.dds",
    I + "event_report_top_win.dds", I + "find_screen_bottom.dds",
    I + "generic_w_box.dds", I + "generic_w_box_125.dds", I + "generic_w_box_small.dds", I + "generic_w_box_smallest.dds",
    I + "idea_military_tab.dds", I + "load_save_bottom.dds", I + "map_modes_bg.dds", I + "minimap.dds",
    I + "add_national_goal_button.dds", I + "add_national_goal_button1.dds", I + "armyoverview_army_tab.dds",
    I + "ongoing_focus_goal.dds", I + "ongoing_focus_goal_polview.dds",
    I + "pol_goal_bg.dds", I + "pol_leader_frame.dds", I + "pol_view_bg.dds", I + "production_win_bottom.dds",
    I + "reorganize_airwings_bottom.dds", I + "research_line_bg.dds", I + "research_top_win.dds",
    I + "select_date_bg.dds", I + "stateview_bg.dds", "gfx/interface/stateview/stateview_bg.dds",
    I + "closebutton.dds", I + "closebutton_small.dds", I + "main_close_button.dds",
    # tech tree
    TT + "tech_info_bg.dds", TT + "tech_info_top_win.dds", TT + "technology_info_bg.dds",
    TT + "techtree_details_progress_bar_frame.dds", TT + "techtree_stripes.dds",
    TT + "techtree_xor_down.dds", TT + "techtree_xor_left.dds", TT + "techtree_xor_right.dds", TT + "techtree_xor_up.dds",
    TT + "techtree_dotline_horisontal.dds", TT + "techtree_dotline_horisontal_anim_strip.dds",
    TT + "techtree_dotline_horisontal_left_anim_strip.dds", TT + "techtree_dotline_horisontal_right_anim_strip.dds",
    TT + "techtree_dotline_vertical.dds", TT + "techtree_dotline_vertical_down_anim_strip.dds",
    TT + "techtree_dotline_vertical_up_anim_strip.dds",
] + [TT + n for n in (
    "techline_center_all_researched.dds", "techline_center_all_strip.dds", "techline_center_bottom_left_anim_strip.dds",
    "techline_center_bottom_left_researched.dds", "techline_center_bottom_right_anim_strip.dds",
    "techline_center_bottom_right_researched.dds", "techline_center_down_anim_strip.dds", "techline_center_down_researched.dds",
    "techline_center_left_anim_strip.dds", "techline_center_left_researched.dds", "techline_center_right_anim_strip.dds",
    "techline_center_right_researched.dds", "techline_center_top_left_anim_strip.dds", "techline_center_top_left_researched.dds",
    "techline_center_top_right_researched.dds", "techline_center_top_right_strip.dds", "techline_center_up_anim_strip.dds",
    "techline_center_up_researched.dds")] + [TT + f"techtree_{n}_tab.dds" for n in (
    "MVLV_tsf", "air", "airdoctrine", "armoury", "artillery", "engineering", "industry", "infantry",
    "landdoctrine", "naval", "navaldoctrine", "special", "support", "tank")] + [
    # idea slots, counters, alerts, ammunition
    I + "add_pol_idea_button.dds", I + "onmap_unit_counter.dds", I + "empty_research_slot_glow.dds",
    "gfx/interface/alerts/theater_alerts_strip.dds", "gfx/interface/ammunition/ammo_bar.dds",
    "gfx/interface/ammunition/ammo_bar_bg.dds",
] + [I + f"idea_slot_{n}.dds" for n in (
    "air_chief", "aircraft_manufacturer", "army_chief", "high_command", "industrial_concern",
    "materiel_manufacturer", "naval_manufacturer", "navy_chief", "political_advisor", "tank_manufacturer", "theorist")] + [
    # topbar
    TB + "background.dds", TB + "armyoverview_buttons_bg.dds", TB + "airoverview_button.dds",
    TB + "armyoverview_button.dds", TB + "navyoverview_button.dds", TB + "button_help.dds", TB + "button_menu.dds",
    TB + "show_dismissed_alerts_icon.dds", TB + "zoom_in.dds", TB + "zoom_out.dds",
]


# textures whose rust/copper trim should read as brass, not alarm red
NO_RED = {I + "stateview_bg.dds", "gfx/interface/stateview/stateview_bg.dds"}


def build(path):
    src = original(path)
    if path in GENERATED:
        out = GENERATED[path](*src.size)
        assert out.size == src.size, (path, out.size, src.size)
        return src, out
    return src, rematerial(src, seed=zlib.crc32(os.path.basename(path).encode()) % 1000,
                           red_ramp=AMBER_R if path in NO_RED else None)


def main(argv):
    paths = list(GENERATED) + REMATERIAL
    if argv[:1] == ["--preview"]:
        cell = 180
        cols = 5
        sheet = Image.new("RGBA", (cols * cell * 2, ((len(paths) + cols - 1) // cols) * cell), (24, 25, 25, 255))
        for i, p in enumerate(paths):
            for j, im in enumerate(build(p)):
                s = min((cell - 6) / im.width, (cell - 6) / im.height, 2)
                im = im.resize((max(1, int(im.width * s)), max(1, int(im.height * s))))
                sheet.alpha_composite(im, ((i % cols) * cell * 2 + j * cell + 3, (i // cols) * cell + 3))
        sheet.save(argv[1])
        return
    for p in paths:
        build(p)[1].save(p)
    print("built", len(paths), "textures")


if __name__ == "__main__":
    main(sys.argv[1:])
