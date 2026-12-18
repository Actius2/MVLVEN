"""Rebuild every bitmap font in gfx/fonts from Montserrat (SIL OFL 1.1).

    python3 tools/fonts/build_fonts.py <dir with Montserrat-*.ttf> [preview.png]

The TTFs come from https://github.com/JulietaUla/Montserrat (fonts/ttf/).
Each font keeps the old file name, line height and baseline, and is sized so
its capitals match the old cap height without running wider than the old text
(Montserrat is a wide face, so long labels would otherwise clip). The baked
look of each font (plain, dark, grey, outlined, map label) is kept from the
font it replaces; see STYLES.
"""
import json, os, sys

import numpy as np
from fontTools.ttLib import TTFont
from PIL import Image, ImageDraw, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
FONTS = os.path.normpath(os.path.join(HERE, "..", "..", "gfx", "fonts"))
SAMPLE = "The quick brown fox jumps over the lazy dog 0123456789"

# GenShinGothic weight -> Montserrat weight. Montserrat Regular is thin at
# 10-12 px, so every step goes one notch heavier.
WEIGHT = {"Regular": "Medium", "dummy": "Medium", "Medium": "SemiBold",
          "Bold": "SemiBold", "Heavy": "Bold"}

# Code points to bake. Anything Montserrat has in these blocks goes in.
RANGES = [(0x20, 0x7E), (0xA0, 0x24F), (0x400, 0x4FF), (0x2000, 0x206F),
          (0x20A0, 0x20CF), (0x2100, 0x215F), (0x2190, 0x21FF),
          (0x2200, 0x22FF), (0x25A0, 0x25FF)]
KERN_RANGE = set(range(0x20, 0x7F)) | set(range(0xC0, 0x180))

WHITE, BLACK = (255, 255, 255), (0, 0, 0)


def style(name):
    """fill rgb, fill alpha, outline px, outline rgb, outline alpha"""
    plain = dict(fill=WHITE, fa=1.0, r=0, oc=BLACK, oa=1.0)
    s = dict(plain)
    if name in ("Arial_14b", "Arial_20b", "vic_22_bl") or "typewriter" in name:
        s["fill"] = BLACK
    elif name == "cg_16b":
        s["fill"] = (198, 196, 198)
    elif name == "hoi_16tooltip3":
        s["fill"] = (236, 235, 236)
    elif name == "vic_18_grey":
        s["fill"] = (165, 166, 165)
    elif name.startswith("Arial_") and name.endswith("s"):
        s.update(r=1)
    elif name == "hoi_20bs":
        s.update(fill=(231, 231, 231), r=2, oa=0.9)
    elif name == "hoi_24header":
        s.update(fill=(247, 251, 247), r=2, oc=(16, 16, 16))
    elif name == "hoi_26mbs":
        s.update(r=2)
    elif name == "hoi_22tech":
        s.update(fill=(189, 195, 189), r=1, oc=(30, 28, 30), oa=0.8)
    elif name == "hoi_33":
        s.update(fill=(156, 158, 156), r=1, oc=(49, 52, 49), oa=0.8)
    elif name == "hoi_mapfont4":
        # map labels: translucent dark body, translucent light rim; the game
        # tints them with the country colour.
        s.update(fill=BLACK, fa=0.5, r=3, oc=(247, 251, 247), oa=0.5)
    return s


def charset(ttf):
    cmap = ttf.getBestCmap()
    out = []
    for a, b in RANGES:
        out += [c for c in range(a, b + 1) if c in cmap]
    return out, cmap


def kern_pairs(ttf, cmap, chars):
    """Pair adjustments (font units) from the GPOS 'kern' feature."""
    gpos = ttf["GPOS"].table
    want = {cmap[c]: c for c in chars if c in KERN_RANGE}
    lookups = set()
    for fr in gpos.FeatureList.FeatureRecord:
        if fr.FeatureTag == "kern":
            lookups.update(fr.Feature.LookupListIndex)
    pairs = {}
    for li in sorted(lookups):
        lk = gpos.LookupList.Lookup[li]
        subs = lk.SubTable
        if lk.LookupType == 9:
            subs = [s.ExtSubTable for s in subs]
        for st in subs:
            if getattr(st, "LookupType", 2) != 2:
                continue
            cov = st.Coverage.glyphs
            if st.Format == 1:
                for i, g1 in enumerate(cov):
                    if g1 not in want:
                        continue
                    for pvr in st.PairSet[i].PairValueRecord:
                        if pvr.SecondGlyph in want and pvr.Value1:
                            v = getattr(pvr.Value1, "XAdvance", 0) or 0
                            pairs.setdefault((want[g1], want[pvr.SecondGlyph]), v)
            elif st.Format == 2:
                cd1, cd2 = st.ClassDef1.classDefs, st.ClassDef2.classDefs
                seconds = [(g, cd2.get(g, 0)) for g in want]
                for g1 in cov:
                    if g1 not in want:
                        continue
                    row = st.Class1Record[cd1.get(g1, 0)].Class2Record
                    for g2, c2 in seconds:
                        v1 = row[c2].Value1
                        v = (getattr(v1, "XAdvance", 0) or 0) if v1 else 0
                        if v:
                            pairs.setdefault((want[g1], want[g2]), v)
    return pairs


def ink_cap(font):
    m = font.getmask2("H", mode="L", anchor="ls")[0]
    a = np.array(Image.frombytes("L", m.size, bytes(m))) if m.size[0] else None
    rows = np.where((a > 60).any(1))[0]
    return rows[-1] - rows[0] + 1


def pick_size(ttf_path, cap, width):
    """Largest size whose caps don't overshoot and whose sample text is no
    wider than the old font's (plus 3%)."""
    best = None
    for tenth in range(60, 1200, 2):
        px = tenth / 10
        f = ImageFont.truetype(ttf_path, px)
        if ink_cap(f) > cap or f.getlength(SAMPLE) > width * 1.03:
            break
        best = px
    return best


def dilate(a, r):
    if r <= 0:
        return a
    h, w = a.shape
    pad = np.pad(a, r + 1)
    out = np.zeros_like(a)
    for dy in range(-r - 1, r + 2):
        for dx in range(-r - 1, r + 2):
            wgt = np.clip(r + 0.5 - np.hypot(dx, dy), 0, 1)
            if wgt <= 0:
                continue
            sh = pad[r + 1 + dy:r + 1 + dy + h, r + 1 + dx:r + 1 + dx + w]
            out = np.maximum(out, sh * wgt)
    return out


def bake(mask, st):
    r = st["r"]
    a = np.pad(mask.astype(np.float32) / 255.0, r)
    o = dilate(a, r) if r else a
    fill = np.array(st["fill"], np.float32)
    oc = np.array(st["oc"], np.float32)
    if r:
        rgb = oc[None, None] * (1 - a[..., None]) + fill[None, None] * a[..., None]
        alpha = o * st["oa"] * (1 - a) + a * st["fa"]
    else:
        rgb = np.broadcast_to(fill, a.shape + (3,))
        alpha = a * st["fa"]
    img = np.dstack([rgb, alpha * 255]).round().clip(0, 255).astype(np.uint8)
    return Image.fromarray(img, "RGBA")


def pack(glyphs):
    """Shelf-pack glyph images into the smallest power-of-two square-ish page."""
    order = sorted(glyphs, key=lambda c: -glyphs[c].height)
    for W in (128, 256, 512, 1024, 2048):
        for H in (W // 2, W):
            x = y = row = 0
            pos = {}
            ok = True
            for c in order:
                g = glyphs[c]
                if x + g.width + 1 > W:
                    x, y, row = 0, y + row + 1, 0
                if y + g.height + 1 > H:
                    ok = False
                    break
                pos[c] = (x, y)
                x += g.width + 1
                row = max(row, g.height)
            if ok:
                return W, H, pos
    raise SystemExit("atlas too big")


def build(name, spec, ttf_dir, faces):
    st = style(name)
    weight = WEIGHT[spec["face"]]
    path = os.path.join(ttf_dir, f"Montserrat-{weight}.ttf")
    ttf, chars, cmap = faces[weight]
    cap, base = spec["cap"], spec["baseline"]
    if spec["outline"] == 0 and st["r"]:     # Arial_*s baked a 1px rim
        cap, base = cap - 2 * st["r"], base - st["r"]
    px = pick_size(path, cap, spec["sample_width"])
    font = ImageFont.truetype(path, px)
    upm = ttf["head"].unitsPerEm
    r = st["r"]

    glyphs, meta = {}, {}
    for c in chars:
        ch = chr(c)
        m, (ox, oy) = font.getmask2(ch, mode="L", anchor="ls")
        adv = round(font.getlength(ch))
        if m.size[0] == 0 or m.size[1] == 0:
            img = Image.new("RGBA", (1, 1), (0, 0, 0, 0))
            ox = oy = 0
            yoff = 0
        else:
            img = bake(np.array(Image.frombytes("L", m.size, bytes(m))), st)
            yoff = base + oy - r
            ox -= r
        glyphs[c] = img
        meta[c] = (ox, yoff, adv)

    W, H, pos = pack(glyphs)
    atlas = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    for c, (x, y) in pos.items():
        atlas.paste(glyphs[c], (x, y))
    atlas.save(os.path.join(FONTS, name + ".dds"))

    kerns = []
    for (a, b), v in sorted(kern_pairs(ttf, cmap, chars).items()):
        amt = round(v * px / upm)
        if amt:
            kerns.append((a, b, amt))

    bold = int(weight in ("SemiBold", "Bold"))
    lines = [
        f'info face="Montserrat {weight}" size={spec["size"]} bold={bold} italic=0 '
        f'charset="" unicode=1 stretchH=100 smooth=1 aa=1 padding=0,0,0,0 '
        f'spacing=1,1 outline={r}',
        f'common lineHeight={spec["lineHeight"]} base={base} scaleW={W} scaleH={H} '
        f'pages=1 packed=0',
        f'page id=0 file="{name}.dds"',
        f"chars count={len(chars)}",
    ]
    for c in chars:
        x, y = pos[c]
        g = glyphs[c]
        ox, yoff, adv = meta[c]
        lines.append(
            f"char id={c:<5} x={x:<5} y={y:<5} width={g.width:<5} height={g.height:<5} "
            f"xoffset={ox:<5} yoffset={yoff:<5} xadvance={adv:<5} page=0  chnl=15")
    lines.append(f"kernings count={len(kerns)}")
    lines += [f"kerning first={a:<5} second={b:<5} amount={v}" for a, b, v in kerns]
    with open(os.path.join(FONTS, name + ".fnt"), "w", encoding="utf-8", newline="\n") as fh:
        fh.write("\n".join(lines) + "\n")
    return px, len(chars), len(kerns), (W, H)


# Vanilla font files the mod's .gfx files ask for but never shipped; made
# here so they come out in Montserrat too instead of falling back to vanilla.
EXTRA = {
    "hoi4_typewriter22_inverted": "hoi4_typewriter22",
    "hoi_16typewriter_inverted": "hoi_16typewriter",
    "hoi_22typewriter_inverted": "hoi_22typewriter",
    "hoi_30": "hoi_30header",
    "standard": "standard_18",
}


def main():
    ttf_dir = sys.argv[1]
    specs = json.load(open(os.path.join(HERE, "specs.json")))
    for new, src in EXTRA.items():
        specs.setdefault(new, dict(specs[src]))
    faces = {}
    for w in set(WEIGHT.values()):
        t = TTFont(os.path.join(ttf_dir, f"Montserrat-{w}.ttf"))
        chars, cmap = charset(t)
        faces[w] = (t, chars, cmap)
    for name, spec in specs.items():
        px, n, k, wh = build(name, spec, ttf_dir, faces)
        print(f"{name:28} {px:5.1f}px  {n} glyphs  {k} kern  {wh[0]}x{wh[1]}")


if __name__ == "__main__":
    main()
