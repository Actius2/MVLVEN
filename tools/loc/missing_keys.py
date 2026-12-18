"""List script keys with no English text.

    python3 tools/loc/missing_keys.py [--json]

Looks at visible events, decisions and their categories, focuses, ideas and
technologies, and checks each name against localisation/english. Base-game
ids that keep the base game's English (see VANILLA_PREFIXES) are skipped.
"""
import glob, json, os, re, sys

ROOT = os.path.normpath(os.path.join(os.path.dirname(__file__), "..", ".."))


def read(p):
    return open(p, encoding="utf-8-sig", errors="replace").read()


def strip_comments(t):
    return re.sub(r"#[^\n]*", "", t)


def blocks(t, start=0):
    """Yield (key, body) for each `key = { ... }` directly inside t[start:]."""
    i, n = start, len(t)
    pat = re.compile(r"([\w.\-@:]+)\s*=\s*\{")
    while i < n:
        m = pat.search(t, i)
        if not m:
            return
        j, d = m.end(), 1
        while j < n and d:
            c = t[j]
            d += c == "{"
            d -= c == "}"
            j += 1
        yield m.group(1), t[m.end():j - 1], m.start()
        i = j


def loc_keys():
    keys = set()
    for p in glob.glob(os.path.join(ROOT, "localisation", "english", "**", "*.yml"), recursive=True):
        for line in read(p).splitlines():
            m = re.match(r'\s*([^\s:#"]+):\d*\s*"', line)
            if m:
                keys.add(m.group(1))
    return keys


def events():
    out = []
    for p in glob.glob(os.path.join(ROOT, "events", "*.txt")):
        t = strip_comments(read(p))
        for k, body, _ in blocks(t):
            if k not in ("country_event", "news_event", "state_event", "unit_leader_event", "operative_leader_event"):
                continue
            if re.search(r"\bhidden\s*=\s*yes", body):
                continue
            eid = re.search(r"\bid\s*=\s*([\w.]+)", body)
            eid = eid.group(1) if eid else "?"
            for kk in re.findall(r"\b(?:title|desc|text)\s*=\s*([\w.]+)", body):
                if kk not in ("yes", "no"):
                    out.append((kk, eid, p))
            for kk, ob, _ in blocks(body):
                if kk == "option":
                    nm = re.search(r"\bname\s*=\s*([\w.]+)", ob)
                    if nm:
                        out.append((nm.group(1), eid, p))
    return out


def decisions():
    out = []
    for p in glob.glob(os.path.join(ROOT, "common", "decisions", "*.txt")):
        t = strip_comments(read(p))
        for cat, body, _ in blocks(t):
            for d, db, _ in blocks(body):
                if re.search(r"\bvisible\s*=\s*\{\s*always\s*=\s*no", db) or re.search(r"\bname\s*=", db[:0]):
                    continue
                nm = re.search(r"^\s*name\s*=\s*([\w.]+)", db, re.M)
                out.append((nm.group(1) if nm else d, cat, p))
    for p in glob.glob(os.path.join(ROOT, "common", "decisions", "categories", "*.txt")):
        t = strip_comments(read(p))
        for cat, body, _ in blocks(t):
            if re.search(r"\bvisible\s*=\s*\{\s*always\s*=\s*no", body):
                continue
            out.append((cat, "category", p))
    return out


def focuses():
    out = []
    for p in glob.glob(os.path.join(ROOT, "common", "national_focus", "*.txt")):
        t = strip_comments(read(p))
        for m in re.finditer(r"\bfocus\s*=\s*\{", t):
            seg = t[m.end():m.end() + 400]
            i = re.search(r"\bid\s*=\s*([\w.\-]+)", seg)
            if i:
                out.append((i.group(1), "focus", p))
    return out


def ideas():
    out = []
    for p in glob.glob(os.path.join(ROOT, "common", "ideas", "*.txt")):
        t = strip_comments(read(p))
        for top, body, _ in blocks(t):
            for cat, cb, _ in blocks(body):
                if cat == "hidden_ideas":
                    continue
                for idea, ib, _ in blocks(cb):
                    if idea in ("designer", "law", "use_list_view") or re.search(r"\bcost\b", idea):
                        continue
                    nm = re.search(r"^\s*name\s*=\s*([\w.]+)", ib, re.M)
                    out.append((nm.group(1) if nm else idea, cat, p))
    return out


def techs():
    out = []
    for p in glob.glob(os.path.join(ROOT, "common", "technologies", "*.txt")):
        t = strip_comments(read(p))
        for top, body, _ in blocks(t):
            if top != "technologies":
                continue
            for tech, tb, _ in blocks(body):
                if tech.startswith("@") or "folder" in tb[:0]:
                    continue
                if re.search(r"\ballow\s*=\s*\{\s*always\s*=\s*no", tb):
                    continue
                out.append((tech, "tech", p))
    return out


def main():
    have = loc_keys()
    vanilla = set([w for w in open(os.path.join(ROOT, "tools", "loc", "vanilla_keys.txt")).read().split() if not w.startswith("#")]) \
        if os.path.exists(os.path.join(ROOT, "tools", "loc", "vanilla_keys.txt")) else set()
    res = {}
    for name, fn in (("events", events), ("decisions", decisions), ("focuses", focuses),
                     ("ideas", ideas), ("techs", techs)):
        seen = set()
        miss = []
        for k, ctx, p in fn():
            if k in have or k in vanilla or k in seen:
                continue
            seen.add(k)
            miss.append((k, ctx, os.path.relpath(p, ROOT)))
        res[name] = miss
    if "--json" in sys.argv:
        json.dump(res, sys.stdout, indent=0)
    else:
        for k, v in res.items():
            print(f"## {k}: {len(v)}")
            for row in v:
                print("  ", *row)


if __name__ == "__main__":
    main()
