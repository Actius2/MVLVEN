# UI kit

Two tools keep the interface in the mod's blue style:

1. **`compose.py` (preferred):** rebuilds vanilla-named frames, windows and buttons out of the mod's own blue pieces (`tiled_window_1b_border`, `tiled_window_2b_border`, `tiled_window_1_scrollbar`, `tiled_plain_bg`, `button_221x34`), using 9-slice scaling so corners and edges stay sharp. Each target and the piece it is built from is listed in `SPEC`. Run `python tools/ui_kit/compose.py`, or add `--preview out.png` for a before/after sheet.
2. **`ui_kit.py` (fallback):** for complex panels that can't be rebuilt from pieces (state view, construction panel, headers, tech-tree arrows), it repaints the art with a palette sampled from the same blue pieces. Its targets are in `targets.txt`.

## Palette re-skin (`ui_kit.py`)

`ui_kit.py` re-skins vanilla grey/brown interface textures so they match the mod's own blue UI
(the topbar, focus tree, research slots and `tiled_window*` frames).

- **Palette:** `BEZEL_RAMP` (frame metal) and `PANEL_RAMP` (dark interiors) in `ui_kit.py`, sampled from the mod's blue textures. Change a colour there and re-run to restyle every target at once.
- **Targets:** `targets.txt`, one texture path per line. Add a path to bring another vanilla texture into the theme.
- **Run:** `python tools/ui_kit/ui_kit.py` from the repo root (needs Pillow and numpy). Sources are read from git revision `SOURCE_REV`, the last commit with the original art, so re-running is safe.
- **Preview:** `python tools/ui_kit/ui_kit.py --preview preview.png` renders before/after pairs.

Leave out textures that encode a state (available, researched, selected, glows), icons, pictures and parchment backgrounds with dark text.
