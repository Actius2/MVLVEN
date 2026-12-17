# UI kit

`ui_kit.py` re-skins vanilla grey/brown interface textures so they match the mod's own blue UI
(the topbar, focus tree, research slots and `tiled_window*` frames).

- **Palette:** `BEZEL_RAMP` (frame metal) and `PANEL_RAMP` (dark interiors) in `ui_kit.py`, sampled from the mod's blue textures. Change a colour there and re-run to restyle every target at once.
- **Targets:** `targets.txt`, one texture path per line. Add a path to bring another vanilla texture into the theme.
- **Run:** `python tools/ui_kit/ui_kit.py` from the repo root (needs Pillow and numpy). Sources are read from git revision `SOURCE_REV`, the last commit with the original art, so re-running is safe.
- **Preview:** `python tools/ui_kit/ui_kit.py --preview preview.png` renders before/after pairs.

Leave out textures that encode a state (available, researched, selected, glows), icons, pictures and parchment backgrounds with dark text.
