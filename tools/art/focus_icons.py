"""MVLVEN focus icons: an original symbol for every national focus.

Each focus is matched to a motif (see motifs.py) by keywords in its name, description and id,
and drawn on a worn gunmetal badge in its country's colour. One texture is made per
motif and colour; the focus files are pointed at them.

    python tools/art/focus_icons.py              # build icons, .gfx and update focus files
    python tools/art/focus_icons.py --sheet p.png # also write a contact sheet
"""
import glob
import json
import os
import re
import sys
import zlib

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

sys.path.insert(0, os.path.dirname(__file__))
from common import ROOT, INK, GUNMETAL, GUNMETAL_D, STEEL, STEEL_HI, PAPER, fbm, rng, save  # noqa: E402
import motifs  # noqa: E402

W, H = 96, 86
SS = 4

COUNTRY = {  # file prefix -> (badge colour, name)
    "UNI": (62, 104, 160), "JAP": (150, 38, 44), "USA": (44, 62, 112), "SOV": (150, 36, 30),
    "EUR": (36, 70, 140), "GEU": (34, 112, 110), "CAN": (164, 46, 40), "AFR": (64, 112, 52),
    "SOA": (120, 118, 40), "CHI": (164, 70, 28), "OSE": (30, 112, 132), "EEA": (112, 40, 58),
    "CEA": (150, 98, 30), "M01": (96, 96, 96), "shared": (88, 92, 88), "BET": (104, 48, 120),
}

# (motif, keywords) - first match wins, so specific motifs come first
RULES = [
    ("gravity", ["g-bomb", "g bomb", "g-element", "gravity", "g-elem", "moonlight", "ml engine", "5th generation reactor"]),
    ("alternative", ["alternative", " 00 unit", "a-01", "a-02", "xg-70", "susanoo", "quantum", "yokohama base", "00 unit", "plan 4", "plan 5"]),
    ("laser", ["laser", "light class", "anti-laser", "anti laser"]),
    ("hive", ["hive", "beta", "reactor", "harvest of", "drift", "gate class"]),
    ("orbital", ["orbit", "space", "satellite", "re-entry", "reentry", "divers", "lunar", "moon"]),
    ("nuclear", ["nuclear", "atomic", "hydrogen", "bomb"]),
    ("tsf", ["tactical surface", "tsf", "xfj", "fighter", "f-22", "f-35", "type-94", "type 94", "shiranui", "takemikaduchi",
             "su-37", "su-47", "eurofighter", "typhoon", "mig", "prototype", "4th gen", "3rd gen", "2nd gen", "1st gen",
             "generation", "pilot", "eishi", "jump unit", "mobile suit", "mecha", "prominence", "argos"]),
    ("armor", ["tank", "armor", "armour", "mechaniz", "vehicle"]),
    ("artillery", ["artillery", "shell", "missile", "rocket", "gun", "bombard", "barrage", "firepower", "cannon", "railgun"]),
    ("navy", ["navy", "naval", "fleet", "ship", "maritime", "port", "dock", "carrier", "harbor", "harbour", "sea ", "seas", "submarine", "marine"]),
    ("air", ["air force", "aircraft", "airfield", "airborne", "aviation", "helicopter", "air "]),
    ("radar", ["radar", "electronic", "computer", "data link", "datalink", "communication", "network", "signal", "c4i", "sensor"]),
    ("intelligence", ["intelligence", "spy", "secret", "covert", "espionage", "operative", "surveillance", "information", "stasi", "counterintelligence"]),
    ("medicine", ["medic", "hospital", "health", "wounded", "doctor", "disease"]),
    ("food", ["food", "agricult", "farm", "ration", "crop", "grain", "fishery", "fisher"]),
    ("resources", ["resource", "oil", "fuel", "steel", "mine", "mining", "ore", "rare earth", "tungsten", "aluminum", "chromium", "rubber", "prospect"]),
    ("refugee", ["refugee", "evacuat", "camp", "displaced", "exile", "homeland", "migrant", "relocat", "settle"]),
    ("research", ["research", "technolog", "science", "scientif", "laborator", "lab", "develop", "study", "institute", "university", "engineer", "innovation", "theory", "academ"]),
    ("factory", ["factory", "industr", "production", "manufactur", "arms ", "plant", "mass-produc", "mass produc", "output"]),
    ("construction", ["construct", "build", "expansion of base", "base function", "facility", "facilities", "housing"]),
    ("rail", ["infrastructure", "road", "rail", "logistic", "supply", "transport", "convoy", "highway"]),
    ("reconstruction", ["reconstruct", "rebuild", "restoration", "restore", "reclamation", "recover", "revival", "revive", "repair"]),
    ("fortification", ["defen", "fortif", "bunker", "bulwark", "line", "wall", "barrier", "hold ", "front", "guard", "protect", "shield"]),
    ("liberation", ["liberat", "counterattack", "counter-attack", "recaptur", "retake", "offensive", "operation", "assault", "attack", "strike", "war ", "battle", "victory", "reclaim", "recover"]),
    ("tactics", ["tactic", "strateg", "plan", "doctrine", "maneuver", "manoeuvre", "coordination", "adjust", "evaluat"]),
    ("army", ["army", "infantry", "division", "troop", "soldier", "conscript", "mobiliz", "draft", "military", "force", "regiment", "corps", "militia", "recruit", "training", "drill", "veteran"]),
    ("command", ["command", "leadership", "headquarter", "general staff", "council", "unified", "central", "chief", "authority", "officer"]),
    ("un", ["united nations", "u.n.", "un ", "international", "world", "global", "jakarta", "humanity", "for the world", "joint", "multinational"]),
    ("diplomacy", ["relation", "alliance", "cooperat", "agreement", "treaty", "friend", "ties", "closer", "pact", "accord", "partner",
                   "negotiat", "support", "aid", "assist", "contribution", "unity with", "rapprochement", "easing", "with the", "with japan",
                   "with europe", "with china", "with the united", "with america"]),
    ("economy", ["econom", "budget", "trade", "fund", "financ", "invest", "market", "consumer", "tax", "bank", "money", "capital", "export", "import", "planned economy"]),
    ("propaganda", ["propaganda", "morale", "public", "media", "unity", "nation", "patriot", "spirit", "rally", "speech", "voice", "pride", "hope"]),
    ("politics", ["government", "politic", "parliament", "election", "constitution", "reform", "law", "democra", "president", "state", "polic", "administration", "bureaucra", "regime", "party", "senate", "congress", "declaration", "amended"]),
    ("island", ["island", "coast", "pacific", "atlantic", "ocean", "strait", "palau", "oceania", "australia"]),
    ("independence", ["independen", "sovereign", "freedom", "autonomy", "self-reliance", "self reliance", "future", "ahead", "new era", "dawn"]),
    ("expansion", ["expan", "territor", "claim", "influence", "superpower", "sphere", "region", "colon", "impact on"]),
]


def match(text):
    for motif, kws in RULES:
        for k in kws:
            # keywords match at the start of a word, so "port" does not hit "support"
            if re.search(r"(?<![a-z0-9])" + re.escape(k.strip()) + (r"(?![a-z])" if k.endswith(" ") else ""), text):
                return motif
    return None


def classify(f):
    """Name first, then id, then description; hive countries always get the hive."""
    if f["file"].startswith("MVLV_H") or f["file"] == "MVLV_BET.txt":
        return "hive"
    for text in (f["name"], f["id"].replace("_", " "), f["desc"]):
        m = match(" %s " % text.lower())
        if m:
            return m
    return "generic"


def country_of(fname):
    m = re.match(r"MVLV_(\w+)\.txt", fname)
    tag = m.group(1) if m else "shared"
    if tag.startswith("H") or tag == "BET":
        return "BET"
    if tag == "shared_focus":
        return "shared"
    return tag if tag in COUNTRY else "shared"


def badge(color, seed):
    w, h = W * SS, H * SS
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    # chamfered plate shape
    shape = Image.new("L", (w, h), 0)
    d = ImageDraw.Draw(shape)
    c = 14 * SS
    pts = [(c, 2 * SS), (w - c, 2 * SS), (w - 2 * SS, c), (w - 2 * SS, h - c), (w - c, h - 2 * SS),
           (c, h - 2 * SS), (2 * SS, h - c), (2 * SS, c)]
    d.polygon(pts, fill=255)
    inner = Image.new("L", (w, h), 0)
    c2 = 12 * SS
    b = 7 * SS
    ImageDraw.Draw(inner).polygon([(c2 + b // 2, b), (w - c2 - b // 2, b), (w - b, c2 + b // 2), (w - b, h - c2 - b // 2),
                                   (w - c2 - b // 2, h - b), (c2 + b // 2, h - b), (b, h - c2 - b // 2), (b, c2 + b // 2)], fill=255)
    a_shape = np.asarray(shape, np.float32) / 255
    a_inner = np.asarray(inner, np.float32) / 255
    n = fbm(w, h, seed, cells=(120, 60, 24, 10))
    rim = np.array(GUNMETAL, np.float32) * (0.75 + 0.5 * n[..., None])
    # bevel light from top-left
    lightn = np.clip(1.15 - (xx + yy) / (w + h) * 0.6, 0.6, 1.2)[..., None]
    rim = rim * lightn
    field_col = np.array(color, np.float32)
    field = field_col * (0.55 + 0.45 * (1 - yy / h))[..., None] * (0.82 + 0.3 * n[..., None])
    rgb = rim * (1 - a_inner[..., None]) + field * a_inner[..., None]
    # inner shadow line + chips
    edge = np.asarray(inner.filter(ImageFilter.FIND_EDGES).filter(ImageFilter.MaxFilter(5)), np.float32) / 255
    rgb = rgb * (1 - 0.55 * edge[..., None])
    chips = (rng(seed).random((h, w)) > 0.9992).astype(np.uint8) * 255
    chips = np.asarray(Image.fromarray(chips).filter(ImageFilter.MaxFilter(3)), np.float32) / 255 * (1 - a_inner) * a_shape
    rgb = rgb * (1 - chips[..., None] * 0.5) + np.array(STEEL, np.float32) * chips[..., None] * 0.5
    # rivets
    for (rx, ry) in ((c * 0.9, h * 0.5), (w - c * 0.9, h * 0.5)):
        pass
    return rgb, a_shape, a_inner


def icon(motif, color, seed):
    rgb, a_shape, a_inner = badge(color, seed)
    w, h = W * SS, H * SS
    size = int(min(w, h) * 0.70)
    m = Image.new("L", (size, size), 0)
    motifs.MOTIFS[motif](motifs.Pen(m))
    sym = Image.new("L", (w, h), 0)
    sym.paste(m, ((w - size) // 2, (h - size) // 2 + SS))
    outline = sym.filter(ImageFilter.MaxFilter(9))
    shadow = outline.filter(ImageFilter.GaussianBlur(6))
    sh = np.asarray(shadow, np.float32) / 255
    ol = np.asarray(outline, np.float32) / 255
    sm = np.asarray(sym, np.float32) / 255
    rgb = rgb * (1 - 0.6 * sh[..., None] * a_inner[..., None])
    rgb = rgb * (1 - ol[..., None]) + np.array(INK, np.float32) * ol[..., None]
    yy = np.mgrid[0:h, 0:w][0].astype(np.float32)
    sym_col = np.array(PAPER, np.float32) * (1.08 - 0.28 * yy / h)[..., None]
    rgb = rgb * (1 - sm[..., None]) + sym_col * sm[..., None]
    # scratches over everything
    n = fbm(w, h, seed + 7, cells=(6, 3))
    rgb = rgb * (0.94 + 0.1 * n[..., None])
    alpha = a_shape * 255
    img = Image.fromarray(np.clip(rgb, 0, 255).astype(np.uint8), "RGB")
    img.putalpha(Image.fromarray(alpha.astype(np.uint8)))
    return img.resize((W, H), Image.LANCZOS)


def load_focuses():
    sys.path.insert(0, os.path.join(ROOT, "tools", "loc"))
    loc = {}
    for f in glob.glob(os.path.join(ROOT, "localisation/english/**/*.yml"), recursive=True):
        for line in open(f, encoding="utf-8-sig", errors="replace"):
            m = re.match(r'\s*([A-Za-z0-9_.\-]+):\d*\s*"(.*)"\s*$', line)
            if m:
                loc[m.group(1)] = m.group(2)
    out = []
    for path in sorted(glob.glob(os.path.join(ROOT, "common/national_focus/MVLV_*.txt"))):
        raw = open(path, encoding="utf-8-sig", errors="replace").read()
        t = re.sub(r"#[^\n]*", "", raw)
        for m in re.finditer(r"(?m)^\s*(focus|shared_focus)\s*=\s*\{", t):
            j = t.index("{", m.start())
            d = 0
            while True:
                if t[j] == "{":
                    d += 1
                elif t[j] == "}":
                    d -= 1
                    if d == 0:
                        break
                j += 1
            b = t[m.start():j]
            idm = re.search(r'\n\s*id\s*=\s*"?([A-Za-z0-9_.]+)"?', b)
            if idm:
                fid = idm.group(1)
                out.append(dict(file=os.path.basename(path), id=fid, name=loc.get(fid, ""), desc=loc.get(fid + "_desc", "")))
    return out


def main(argv):
    focuses = load_focuses()
    used = {}
    assign = {}
    for f in focuses:
        motif = classify(f)
        tag = country_of(f["file"])
        key = "%s_%s" % (motif, tag.lower())
        used[key] = (motif, tag)
        assign[(f["file"], f["id"])] = "GFX_focus_mvlv_" + key
    # textures
    for key, (motif, tag) in sorted(used.items()):
        # Seed from the icon's own name, so adding a focus elsewhere doesn't repaint every icon.
        img = icon(motif, COUNTRY[tag], seed=zlib.crc32(key.encode()) % 100000)
        save(img, "gfx/interface/goals/mvlv/focus_mvlv_%s.dds" % key)
    # sprites + shine
    gfx = ["# Generated by tools/art/focus_icons.py\nspriteTypes = {\n"]
    shine = ["# Generated by tools/art/focus_icons.py\nspriteTypes = {\n"]
    for key in sorted(used):
        tex = "gfx/interface/goals/mvlv/focus_mvlv_%s.dds" % key
        gfx.append('\tSpriteType = {\n\t\tname = "GFX_focus_mvlv_%s"\n\t\ttexturefile = "%s"\n\t}\n' % (key, tex))
        shine.append('''	SpriteType = {
		name = "GFX_focus_mvlv_%s_shine"
		texturefile = "%s"
		effectFile = "gfx/FX/buttonstate.lua"
		animation = {
			animationmaskfile = "%s"
			animationtexturefile = "gfx/interface/goals/shine_overlay.dds"
			animationrotation = -90.0
			animationlooping = no
			animationtime = 0.75
			animationdelay = 0
			animationblendmode = "add"
			animationtype = "scrolling"
			animationrotationoffset = { x = 0.0 y = 0.0 }
			animationtexturescale = { x = 1.0 y = 1.0 }
		}
		animation = {
			animationmaskfile = "%s"
			animationtexturefile = "gfx/interface/goals/shine_overlay.dds"
			animationrotation = 90.0
			animationlooping = no
			animationtime = 0.75
			animationdelay = 0
			animationblendmode = "add"
			animationtype = "scrolling"
			animationrotationoffset = { x = 0.0 y = 0.0 }
			animationtexturescale = { x = 1.0 y = 1.0 }
		}
		legacy_lazy_load = no
	}
''' % (key, tex, tex, tex))
    gfx.append("}\n")
    shine.append("}\n")
    open(os.path.join(ROOT, "interface/MVLV_focus_icons.gfx"), "w", encoding="utf-8").write("".join(gfx))
    open(os.path.join(ROOT, "interface/MVLV_focus_icons_shine.gfx"), "w", encoding="utf-8").write("".join(shine))
    # point focus files at the new icons
    changed = 0
    for path in sorted(glob.glob(os.path.join(ROOT, "common/national_focus/MVLV_*.txt"))):
        fname = os.path.basename(path)
        raw = open(path, encoding="utf-8-sig", errors="replace").read()
        out = []
        pos = 0
        for m in re.finditer(r'(?m)^(\s*)id\s*=\s*"?([A-Za-z0-9_.]+)"?', raw):
            pass
        # replace the icon line that belongs to each focus block
        def fix_block(mb):
            nonlocal changed
            block = mb.group(0)
            idm = re.search(r'\n\s*id\s*=\s*"?([A-Za-z0-9_.]+)"?', block)
            if not idm:
                return block
            new = assign.get((fname, idm.group(1)))
            if not new:
                return block
            nb, n = re.subn(r"(\n(\s*)icon\s*=\s*)(\"?[A-Za-z0-9_]+\"?)", lambda x: x.group(1) + new, block, count=1)
            if n == 0:
                ind = re.search(r"\n(\s*)id\s*=", block).group(1)
                nb = block.replace(idm.group(0), idm.group(0) + "\n%sicon = %s" % (ind, new), 1)
            changed += 1
            return nb
        new_raw = replace_blocks(raw, fix_block)
        if new_raw != raw:
            open(path, "w", encoding="utf-8").write(new_raw)
    json.dump({"%s:%s" % k: v for k, v in assign.items()}, open(os.path.join(ROOT, "tools/art/focus_icon_assignments.json"), "w"), indent=1, sort_keys=True)
    print(len(focuses), "focuses,", len(used), "icons,", changed, "updated")
    if "--sheet" in argv:
        sheet(argv[argv.index("--sheet") + 1])


def replace_blocks(raw, fn):
    """Apply fn to each top-level focus/shared_focus block, ignoring braces inside comments."""
    out = []
    i = 0
    for m in re.finditer(r"(?m)^[ \t]*(focus|shared_focus)\s*=\s*\{", raw):
        if m.start() < i:
            continue
        j = raw.index("{", m.start())
        d = 0
        k = j
        while k < len(raw):
            ch = raw[k]
            if ch == "#":
                k = raw.find("\n", k)
                if k == -1:
                    k = len(raw)
                continue
            if ch == "{":
                d += 1
            elif ch == "}":
                d -= 1
                if d == 0:
                    break
            k += 1
        out.append(raw[i:m.start()])
        out.append(fn(re.match(r"[\s\S]*", raw[m.start():k + 1])))
        i = k + 1
    out.append(raw[i:])
    return "".join(out)


def sheet(path):
    names = sorted(motifs.MOTIFS)
    tags = ["UNI", "JAP", "USA", "SOV", "EUR", "BET"]
    cols = len(names)
    im = Image.new("RGB", (cols * (W + 6) + 6, len(tags) * (H + 6) + 6), (30, 30, 30))
    for r, tag in enumerate(tags):
        for c, n in enumerate(names):
            ic = icon(n, COUNTRY[tag], seed=c)
            im.paste(ic, (6 + c * (W + 6), 6 + r * (H + 6)), ic)
    im.save(path)


if __name__ == "__main__":
    main(sys.argv[1:])
