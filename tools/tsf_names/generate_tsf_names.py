"""Generate per-nation TSF division name lists and TSF starting templates.

Run from the mod root:  python tools/tsf_names/generate_tsf_names.py

Writes:
  common/units/names_divisions/MVLV_TSF_nation_names_divisions.txt
  history/units/<TAG>_TSF_templates.txt   (copy of MVLV_TSF.txt using <TAG>_TSF_01/02)

Every nation gets two groups, built the same way so the lists stay consistent:

  <TAG>_TSF_01  line units.   Slots 1..LINE_SLOTS are "<ordinal> <line name>".
                Canon units from the Muv-Luv wiki replace the slot with their real
                number, so e.g. JAP slot 133 is the 133rd Tactical Armored Regiment.
  <TAG>_TSF_02  named units.  Canon named units come first (slots 1..k), then the
                list continues as "<ordinal> <elite name>" up to ELITE_SLOTS.

Past the end of the ordered list the game uses fallback_name ("%d <name>"), so a
nation never runs out of names.

To add or fix a canon unit, edit NATIONS below and re-run the script.
"""
import os
import re

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
NAMES_OUT = os.path.join(ROOT, "common", "units", "names_divisions", "MVLV_TSF_nation_names_divisions.txt")
TEMPLATE_SRC = os.path.join(ROOT, "history", "units", "MVLV_TSF.txt")
TEMPLATE_OUT = os.path.join(ROOT, "history", "units", "{tag}_TSF_templates.txt")

LINE_SLOTS = 300
ELITE_SLOTS = 150
DIVISION_TYPES = '"MVLV_tsf_battalion" "MVLV_tsf_specialForces_battalion" "MVLV_tsf_support_battalion"'

# line_canon: {number: "name with %d where the number goes"}
# elite_canon: unnumbered or famous units, in the order they should be handed out.
NATIONS = [
    dict(
        tag="JAP", label="Empire of Japan",
        line_group="Imperial Army Tactical Armored Regiments", line="Tactical Armored Regiment",
        line_canon={
            1: "%dst Tactical Armored Regiment (Capital Defence)",
            31: "%dst Tactical Armored Unit 'Lightning'",
            66: "%dth Tactical Armored Battalion 'Hunter'",
            133: "%drd Tactical Armored Regiment",
            404: "%dth Tactical Armored Battalion",
        },
        elite_group="Imperial Royal Guard and Special TSF Units", elite="Independent Tactical Armored Squadron",
        elite_canon=[
            "Royal Guard 1st Guard Regiment",
            "Royal Guard 2nd Guard Regiment",
            "Royal Guard 3rd Guard Battalion",
            "Royal Guard 16th Guard Battalion",
            "Royal Guard 19th Independent Guard Company 'Blood'",
            "Royal Guard 24th Guard Regiment",
            "Royal Guard White Fang Squadron",
            "Royal Guard Hydra Squadron",
            "Royal Guard Migrant Provisional Squadron",
            "Blade Squadron (Continental Expeditionary Force)",
            "Steel Lance Armor Regiment",
            "Imperial Navy 17th Tactical Armored Unit 'Stingray'",
            "Imperial Marines 19th Squadron 'Salamander'",
            "First Independent Northern Squadron",
        ],
    ),
    dict(
        tag="UNI", label="United Nations",
        line_group="UN Tactical Armored Battalions", line="UN Tactical Armored Battalion",
        line_canon={},
        elite_group="UN Special Mission Units", elite="UN Special Mission Squadron",
        elite_canon=[
            "A-01 Special Task Force",
            "207th Training Squadron",
            "Argos Test Flight",
            "Aquila Squadron (6th Orbital Diver Corps)",
        ],
    ),
    dict(
        tag="USA", label="United States",
        line_group="US Army Tactical Armored Battalions", line="Tactical Armored Battalion",
        line_canon={
            108: "%dth Tactical Armored Battalion",
            117: "%dth Tactical Armored Battalion",
            132: "%dnd Tactical Armored Battalion",
        },
        elite_group="US Navy and Marine TSF Squadrons", elite="Tactical Surface Fighter Squadron",
        elite_canon=[
            "Infinities Test Squadron",
            "VF-133 'Raging Busters'",
            "VMF-318 'Black Knives'",
            "VMF-536 'Bloody Nightmare'",
            "VMA-218 'Landing Stingers'",
            "26th Marine Tactical Armored Group",
            "12th Marine Tactical Armored Group",
            "Nellis Aggressor Squadron 'Flankers'",
        ],
    ),
    dict(
        tag="SOV", label="Soviet Union",
        line_group="Soviet Army Tactical Armored Divisions", line="Tactical Armored Division",
        line_canon={
            967: "%dth Tactical Armored Division",
        },
        elite_group="Soviet Independent TSF Battalions", elite="Independent Tactical Armored Battalion",
        elite_canon=[
            "211th Battalion 'Zhar'",
            "331st Special Experimental Development Squadron 'Idol'",
        ],
    ),
    dict(
        tag="EUR", label="European Union",
        line_group="EU Tactical Armoured Battalions", line="Tactical Armoured Battalion",
        line_canon={
            1: "%dst Tactical Armoured Force",
            44: "JA%d 'Zerberus' Battalion",
            521: "%dst Tactical Armoured Battalion 'La Falange di Pirro'",
        },
        elite_group="EU Named TSF Units", elite="Tactical Armoured Squadron",
        elite_canon=[
            "Lorraine Regiment (Franco-German Brigade)",
            "Alsace Regiment (Franco-German Brigade)",
            "Mulhouse Special Forces Unit",
            "Leaping Jaguars",
            "Rain Dancers",
            "Slechtvalk Flight",
            "109th Independent TSA Squadron 'Kanonendoktor'",
        ],
    ),
    dict(
        tag="EEA", label="Eastern European Socialist Alliance",
        line_group="NVA Tactical Surface Fighter Squadrons", line="Tactical Surface Fighter Squadron",
        line_canon={
            2: "%dnd Tactical Armoured Force",
            609: "%dth Tactical Surface Fighter Squadron",
            611: "%dth Tactical Surface Fighter Squadron",
            666: "%dth Tactical Surface Fighter Squadron 'Schwarzesmarken'",
        },
        elite_group="Stasi and NVA Special Battalions", elite="Independent Tactical Armoured Battalion",
        elite_canon=[
            "Werewolf Battalion",
            "Berlin Battalion",
            "Hannibal Battalion",
            "Hannibal Special Composite Air Group",
            "Borkwalde Squadron",
            "Küper Test Flight",
        ],
    ),
    dict(
        tag="CHI", label="Unified Front of China",
        line_group="Unified Front Tactical Armored Divisions", line="Tactical Armored Division",
        line_canon={},
        elite_group="Unified Front Independent TSF Squadrons", elite="Independent Tactical Armored Squadron",
        elite_canon=["Bao-Feng Test Flight"],
    ),
    dict(
        tag="GEU", label="Great East Asia Union",
        line_group="Great East Asia Union Tactical Armored Regiments", line="Tactical Armored Regiment",
        line_canon={}, elite_group="Great East Asia Union Independent TSF Squadrons",
        elite="Independent Tactical Armored Squadron", elite_canon=[],
    ),
    dict(
        tag="OSE", label="Oceania",
        line_group="Oceanian Tactical Armoured Squadrons", line="Tactical Armoured Squadron",
        line_canon={}, elite_group="Oceanian Independent TSF Squadrons",
        elite="Independent Tactical Armoured Squadron", elite_canon=[],
    ),
    dict(
        tag="CAN", label="Canada",
        line_group="Canadian Tactical Armoured Squadrons", line="Tactical Armoured Squadron",
        line_canon={}, elite_group="Canadian Independent TSF Squadrons",
        elite="Independent Tactical Armoured Squadron", elite_canon=[],
    ),
    dict(
        tag="CEA", label="Central America",
        line_group="Central American Tactical Armored Battalions", line="Tactical Armored Battalion",
        line_canon={}, elite_group="Central American Independent TSF Squadrons",
        elite="Independent Tactical Armored Squadron", elite_canon=[],
    ),
    dict(
        tag="SOA", label="South America",
        line_group="South American Tactical Armored Battalions", line="Tactical Armored Battalion",
        line_canon={}, elite_group="South American Independent TSF Squadrons",
        elite="Independent Tactical Armored Squadron", elite_canon=[],
    ),
    dict(
        tag="AFR", label="African Union",
        line_group="African Union Tactical Armoured Battalions", line="Tactical Armoured Battalion",
        line_canon={}, elite_group="African Union Independent TSF Squadrons",
        elite="Independent Tactical Armoured Squadron", elite_canon=[],
    ),
]

HEADER = """# Per-nation TSF division names. GENERATED by tools/tsf_names/generate_tsf_names.py: edit that script, not this file.
#
# Each nation has two groups:
#   <TAG>_TSF_01  line units: numbered "<ordinal> <unit type>", with canon Muv-Luv units at their real numbers.
#   <TAG>_TSF_02  named units: canon named units from the Muv-Luv wiki first, then numbered independent units.
# Once a list runs out, fallback_name keeps numbering forever.
# Nations without a list here keep using the shared MVLV_TSF_01 / MVLV_TSF_02 groups.
"""


def ordinal(n):
    if 10 <= n % 100 <= 20:
        return "th"
    return {1: "st", 2: "nd", 3: "rd"}.get(n % 10, "th")


def check_canon_number(num, name):
    if "%d" not in name:
        raise ValueError("line canon name needs %%d: %r" % name)
    shown = name.replace("%d", str(num))
    # catch a wrong suffix such as "%dth" on 31
    m = re.search(r"%d(st|nd|rd|th)", name)
    if m and m.group(1) != ordinal(num):
        raise ValueError("wrong ordinal for %d in %r" % (num, name))
    return shown


def group(key, title, tag, entries, fallback):
    out = [
        "%s = {" % key,
        '\tname = "%s"' % title,
        "\tfor_countries = { %s }" % tag,
        "\tcan_use = { always = yes }",
        "\tdivision_types = { %s }" % DIVISION_TYPES,
        '\tfallback_name = "%s"' % fallback,
        "\tordered = {",
    ]
    for num, name in entries:
        out.append('\t\t%d = { "%s" }' % (num, name))
    out += ["\t}", "}", ""]
    return out


def build_names():
    lines = [HEADER]
    for n in NATIONS:
        tag = n["tag"]
        lines.append("### %s (%s)" % (n["label"], tag))
        line_entries = []
        for num in range(1, max([LINE_SLOTS] + list(n["line_canon"])) + 1):
            if num in n["line_canon"]:
                name = n["line_canon"][num]
                check_canon_number(num, name)
            elif num > LINE_SLOTS:
                continue
            else:
                name = "%%d%s %s" % (ordinal(num), n["line"])
            line_entries.append((num, name))
        lines += group("%s_TSF_01" % tag, n["line_group"], tag, line_entries, "%%d %s" % n["line"])

        elite_entries = []
        for i, name in enumerate(n["elite_canon"], 1):
            if "%" in name or '"' in name:
                raise ValueError("named unit must be plain text: %r" % name)
            elite_entries.append((i, name))
        for num in range(len(n["elite_canon"]) + 1, ELITE_SLOTS + 1):
            elite_entries.append((num, "%%d%s %s" % (ordinal(num), n["elite"])))
        lines += group("%s_TSF_02" % tag, n["elite_group"], tag, elite_entries, "%%d %s" % n["elite"])
    return "\n".join(lines)


def write(path, text):
    with open(path, "w", encoding="utf-8-sig", newline="\n") as f:
        f.write(text)


def main():
    write(NAMES_OUT, build_names())
    with open(TEMPLATE_SRC, encoding="utf-8-sig") as f:
        src = f.read()
    for group_id in ("MVLV_TSF_01", "MVLV_TSF_02"):
        if src.count(group_id) != 1:
            raise SystemExit("expected one %s in MVLV_TSF.txt" % group_id)
    for n in NATIONS:
        tag = n["tag"]
        text = ("# GENERATED by tools/tsf_names/generate_tsf_names.py from MVLV_TSF.txt, with %s name groups.\n" % tag
                + src.replace("MVLV_TSF_01", tag + "_TSF_01").replace("MVLV_TSF_02", tag + "_TSF_02"))
        write(TEMPLATE_OUT.format(tag=tag), text)
    print("wrote %d nations" % len(NATIONS))


if __name__ == "__main__":
    main()
