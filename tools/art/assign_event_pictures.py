"""Give every visible MVLVEN event that has no picture (or the overused GFX_beta_event_1) one of the
painted scenes from tools/art/scenes.py, chosen from the words of its title and description.

    python tools/art/assign_event_pictures.py           # edit events/*.txt in place
    python tools/art/assign_event_pictures.py --dry     # only print the choices
"""
import glob
import os
import re
import sys

ROOT = os.path.normpath(os.path.join(os.path.dirname(__file__), "..", ".."))

# First match wins. Patterns are matched at word starts, case-insensitively.
RULES = [
    ("g_bomb", r"g-?bomb|g-?element|gravit|moonlight|xg-?70|alternative (iv|v)\b|redshift|5th"),
    ("orbital_drop", r"orbit|space|lunar|moon|satellite|re-?entry|drop|shuttle|hss"),
    ("laser_sky", r"laser|aircraft|air ?force|sky|airspace|anti-?air"),
    ("hive_front", r"hive|beta|invasion|offensive|onslaught|horde|front ?line|attack"),
    ("ruined_city", r"erupt|earthquake|seismic|fall|ruin|lost|collapse|destroy|evacuat|surviv|disaster|casualt|retreat"),
    ("refugee_fleet", r"refugee|exile|fleet|migrat|ship|navy|naval|evacuee"),
    ("coastal_guns", r"coast|shore|strait|island|defen[cs]e|fortif|line\b|wall"),
    ("war_factory", r"ammunition|purchas|compensat|industr|factor|production|econom|resource|supply|food|labou?r|plant|reconstruct"),
    ("hangar", r"tsf|tactical surface|mech|prototype|develop|research|units?\b|squadron|pilot|tests?\b|testing|technolog|xm3"),
    ("tsf_sortie", r"sortie|deploy|operation|counter|strike|army|division|troops|mobili|volunteer"),
    ("council", r"un\b|united nations|council|government|election|parliament|treaty|alliance|politic|diplom|"
                r"emperor|shogun|minister|leader|coup|reform|agree|conference|summit|law\b|negotiat|delegation|resolution|declaration|unification|exchange|death|mourn"),
]
DEFAULT = "council"


def load_loc():
    loc = {}
    for f in glob.glob(os.path.join(ROOT, "localisation", "**", "*.yml"), recursive=True):
        for line in open(f, encoding="utf-8-sig", errors="replace"):
            m = re.match(r'\s*([\w.\-]+):\d*\s*"(.*)"', line)
            if m:
                loc.setdefault(m.group(1), m.group(2))
    return loc


def classify(*texts):
    """Try the title first, then the description."""
    for text in texts:
        t = text.replace("\\n", " ").lower()
        for scene, pat in RULES:
            if re.search(r"(?<![a-z])(" + pat + ")", t):
                return scene
    return DEFAULT


def top_level_events(text):
    """Yield (kind, start, end) of each top-level event block, ignoring comments."""
    clean = re.sub(r"#[^\n]*", lambda m: " " * len(m.group(0)), text)
    depth, i = 0, 0
    pat = re.compile(r"\b(country_event|news_event|state_event|unit_leader_event|operative_leader_event)\s*=\s*\{")
    while i < len(clean):
        if depth == 0:
            m = pat.match(clean, i)
            if m:
                j, d = m.end(), 1
                while d and j < len(clean):
                    d += {"{": 1, "}": -1}.get(clean[j], 0)
                    j += 1
                yield m.group(1), i, j, clean[i:j]
                i = j
                continue
        c = clean[i]
        if c == "{":
            depth += 1
        elif c == "}":
            depth -= 1
        i += 1


def main(argv):
    dry = "--dry" in argv
    loc = load_loc()
    total = 0
    for f in sorted(glob.glob(os.path.join(ROOT, "events", "*.txt"))):
        raw = open(f, "rb").read()
        bom = raw.startswith(b"\xef\xbb\xbf")
        text = raw.decode("utf-8-sig", errors="replace")
        edits = []
        for kind, s, e, clean in top_level_events(text):
            if re.search(r"\bhidden\s*=\s*yes", clean):
                continue
            tm = re.search(r"\btitle\s*=\s*\"?([\w.\-]+)", clean)
            if not tm:
                continue
            pm = re.search(r"\bpicture\s*=\s*(\S+)", clean)
            if pm and "beta_event_1" not in pm.group(1):
                continue
            dm = re.search(r"\bdesc\s*=\s*\"?([\w.\-]+)", clean)
            title = loc.get(tm.group(1), tm.group(1))
            desc = loc.get(dm.group(1), "") if dm else ""
            scene = classify(title, desc)
            words = title + " | " + desc
            sprite = ("GFX_mvlv_news_ev_" if kind == "news_event" else "GFX_mvlv_ev_") + scene
            if pm:
                a, b = s + pm.start(1), s + pm.end(1)
                edits.append((a, b, sprite))
            else:
                line_end = text.index("\n", s + tm.end())
                indent = re.match(r"[ \t]*", text[text.rfind("\n", 0, s + tm.start()) + 1:]).group(0)
                edits.append((line_end, line_end, "\n" + indent + "picture = " + sprite))
            idm = re.search(r"\bid\s*=\s*([\w.]+)", clean)
            print(os.path.basename(f), idm and idm.group(1), "->", scene, "|", words[:70])
        if edits and not dry:
            for a, b, new in sorted(edits, reverse=True):
                text = text[:a] + new + text[b:]
            open(f, "wb").write((b"\xef\xbb\xbf" if bom else b"") + text.encode("utf-8"))
        total += len(edits)
    print(total, "events given pictures")


if __name__ == "__main__":
    main(sys.argv[1:])
