# Desolate UI theme

A from-scratch interface theme for MVLVEN: worn gunmetal plates, chipped steel edges, rivets,
grime, CRT scan-lines, signal amber for anything active, and CRT green for anything finished.
It aims for the grey, exhausted, under-siege tone of Muv-Luv Alternative instead of a clean sci-fi look.

| File | What it holds |
|---|---|
| `materials.py` | Palette (`INK`, `VOID`, `GUNMETAL`, `STEEL`, `AMBER`, `CRT`, `RED`, `PAPER`) and procedural materials (plate, mesh, scan-lines, bevels, chips, rivets, hazard stripes). |
| `components.py` | Reusable parts: `window`, `panel`, `button`/`button_strip`, `bar`, `state_tile`. |
| `build.py` | Maps every UI texture to a recipe. `GENERATED` are drawn from scratch; `REMATERIAL` keeps the layout of art the game depends on (topbar, state view, pop-ups, tabs with icons) but redraws every pixel in the theme palette and grain. |

State colours: unavailable = dark plate, available = steel with a corner tick, researching = amber, researched/completed = CRT green.

Run from the repo root (needs Pillow and numpy):

    python tools/ui_theme/build.py                 # rebuild all textures
    python tools/ui_theme/build.py --preview p.png # before/after sheet

Change a colour in `materials.py` and re-run to restyle everything at once. Sources are read from git
revision `SOURCE_REV`, so rebuilds are repeatable. Icons, pictures, portraits, decision and focus art
are not part of the theme.

## Unit and division icons

`unit_icons.py` rebuilds every counter icon in `gfx/interface/counters/` in one style: the original
cut-out shape redrawn flat in a faction colour (UN steel for humans, muted red for BETA, amber for the
XG-70) next to a gunmetal label plate with a text code or the original NATO symbol. Labels and colours
are set in the `ICONS` table. Run `python tools/ui_theme/unit_icons.py` (add `--preview out.png` for a sheet).

### Emblems

`emblems.py` holds an original vector emblem for every unit counter except the standard TSF
battalion, which keeps its cut-out silhouette. `unit_icons.py` maps each icon to its emblem
(`EMBLEM`) and renders it at 76x42 for the counter and 30x12 for the map icon.

`glyphs.py` holds a second, symbolic set (anchor, crosshair, shell, claw ...), which is the
default build. `python tools/ui_theme/unit_icons.py --style figures` builds the unit drawings instead.
