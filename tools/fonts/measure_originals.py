"""One-off: record the metrics of the fonts the mod shipped before the
Montserrat switch (GenShinGothic-based), so build_fonts.py can match them.

    python3 tools/fonts/measure_originals.py  > tools/fonts/specs.json

Only needs to be re-run if someone restores the old .fnt/.dds files.
"""
import glob, json, os, re, sys
from PIL import Image

ROOT = os.path.join(os.path.dirname(__file__), "..", "..", "gfx", "fonts")
SAMPLE = "The quick brown fox jumps over the lazy dog 0123456789"


def parse(path):
    d = {"chars": {}}
    for line in open(path, encoding="utf-8-sig", errors="replace"):
        kv = dict(re.findall(r'(\w+)=("[^"]*"|\S+)', line))
        t = line.split(" ", 1)[0]
        if t == "char":
            d["chars"][int(kv["id"])] = {k: int(v) for k, v in kv.items()}
        elif t in ("info", "common"):
            d[t] = kv
    return d


specs = {}
for f in sorted(glob.glob(os.path.join(ROOT, "*.fnt"))):
    n = os.path.basename(f)[:-4]
    if n.startswith("mapfont_chn") or re.match(r"hoi_mapfont4_\d", n):
        continue
    d = parse(f)
    ol = int(d["info"].get("outline", 0))
    pg = "hoi_mapfont4_0.dds" if n == "hoi_mapfont4" else n + ".dds"
    im = Image.open(os.path.join(ROOT, pg)).convert("RGBA")
    c = d["chars"][ord("H")]
    g = im.crop((c["x"], c["y"], c["x"] + c["width"], c["y"] + c["height"]))
    bb = g.getchannel("A").point(lambda v: 255 if v > 60 else 0).getbbox()
    specs[n] = {
        "face": d["info"]["face"].strip('"').split()[-1],
        "size": int(d["info"]["size"]),
        "lineHeight": int(d["common"]["lineHeight"]),
        "baseline": c["yoffset"] + bb[3] - ol,
        "cap": bb[3] - bb[1] - 2 * ol,
        "outline": ol,
        "sample_width": sum(d["chars"][ord(ch)]["xadvance"] for ch in SAMPLE),
    }
json.dump(specs, sys.stdout, indent=1)
