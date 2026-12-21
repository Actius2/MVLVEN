"""Generate the story and world news events added in the flavor pass.

    python3 tools/loc/flavor_events.py

Writes events/MVLV_flavor_events.txt and
localisation/english/replace/MVLV_flavor_events_l_english.yml from the
tables below, so script and text always match. Each story event fires a few
days after its country completes the named focus. A story event can also send
a world news event to every country.
"""
import os

ROOT = os.path.normpath(os.path.join(os.path.dirname(__file__), "..", ".."))

# (id, tag, focus, picture, title, desc, [(option text, effect script)], news id or None)
STORY = [
    # European Union
    (1, "EUR", "EUR_RebuildLondon", "GFX_mvlv_start_good",
     "The Bells of St Paul's",
     "For the first time since the Battle of London, the bells of St Paul's Cathedral rang out over the city this morning. Half of London is still rubble and the Channel coast is a fortress, but crowds gathered in the streets to listen. Whatever the generals say, the people of Europe have decided that London will live.",
     [("London endures.", "add_stability = 0.03\n\t\tadd_war_support = 0.03")], None),
    (2, "EUR", "EUR_JointEuroCommand", "GFX_mvlv_shireibu",
     "Who Commands Europe?",
     "The new European Union Command exists on paper, but the old armies have not forgotten their flags. The French insist the Joint Staff sit in Paris-in-exile in Quebec, the British want it in London, and the West Germans quietly point out that they have done most of the fighting. A decision cannot wait any longer.",
     [("A British-led staff in London.", "add_political_power = 75"),
      ("A rotating command shared by all.", "add_stability = 0.05\n\t\tadd_political_power = -25"),
      ("Give it to the front-line veterans.", "army_experience = 25")], None),
    (3, "EUR", "EUR_ParticipateinAL4", "GFX_mvlv_un_shireibu",
     "An Unlisted Line Item",
     "A parliamentary auditor has found a large sum in the defense budget marked only as \"Pacific cooperation\". It is, of course, our covert share of Alternative IV. Some ministers want to brief the European Parliament before the press finds it. Others say that every person who knows is one more leak to Washington.",
     [("Keep it buried.", "add_political_power = 50\n\t\tadd_stability = -0.02"),
      ("Brief a closed session of Parliament.", "add_political_power = -50\n\t\tadd_stability = 0.04")], None),
    (4, "EUR", "EUR_DeployModifiedHuman", "GFX_mvlv_shirei",
     "The Price of Strength",
     "The first platoons of surgically and chemically modified soldiers have reached the front. Their reaction times and tolerance for G-loads are remarkable. So is the number of them who will not live to forty. A chaplain's letter describing the program has begun to circulate in the refugee camps.",
     [("They volunteered. Continue.", "army_experience = 30\n\t\tadd_stability = -0.04"),
      ("Restrict it to volunteers with full disclosure.", "army_experience = 10\n\t\tadd_stability = 0.02")], None),
    (5, "EUR", "EUR_TheTrueEuropeanUnion", "GFX_mvlv_start_good",
     "One Europe",
     "Ministers from East and West sat at the same table in Brussels-in-exile today and signed the treaty that ends the division of Europe. Neither bloc has a continent left to argue over. What remains is a single people with a single enemy.",
     [("Europe stands together.", "add_political_power = 100\n\t\tadd_stability = 0.05\n\t\tset_cosmetic_tag = EUR_FEDERATION")], 1),
    (6, "EUR", "EUR_LessonsFromBattleofLondon", "GFX_mvlv_shirei",
     "Veterans of London",
     "The officers who held the line at London have finished their report. Its conclusion is blunt: the city was saved by small units fighting in the ruins, not by the plans drawn up at headquarters. The staff college wants the survivors to teach the next generation.",
     [("Send them to the academies.", "army_experience = 20\n\t\tadd_political_power = -25"),
      ("We need them at the front.", "add_war_support = 0.04")], None),

    # COSEAN
    (11, "GEU", "geug_7", "GFX_mvlv_shireibu",
     "Refugees or Terrorists?",
     "Another fuel depot in Sumatra has been bombed. The attackers came from the refugee camps, and the Refugee Liberation Front has claimed responsibility. The camp councils say the bombers do not speak for them. The army says it cannot tell the difference.",
     [("Seal the camps.", "add_stability = 0.03\n\t\tadd_war_support = -0.02"),
      ("Work with the camp councils.", "add_political_power = -40\n\t\tadd_stability = 0.05")], None),
    (12, "GEU", "geu_is_god", "GFX_mvlv_un_shireibu",
     "The Jakarta Accord",
     "In Jakarta the member states of COSEAN have agreed to pool their armies, their budgets and their refineries for the war. Nobody pretends it will be easy. Half the delegates were refugees themselves ten years ago.",
     [("Unity is survival.", "add_political_power = 75\n\t\tadd_stability = 0.03\n\t\tset_cosmetic_tag = GEU_UNION")], 2),
    (13, "GEU", "geu_rep10", "GFX_mvlv_start_good",
     "The Jungle Highway",
     "The highway through the jungles of Borneo is finally open. Convoys that used to take a week by sea now take two days by road, safe from the Laser class that watch the strait. The engineers who built it are already being called the most valuable soldiers in the alliance.",
     [("Get the convoys moving.", "add_political_power = 25\n\t\tarmy_experience = 10")], None),
    (14, "GEU", "geu_kaihatu13", "GFX_mvlv_hive_capitulation",
     "Back to India",
     "COSEAN engineers have landed on the Indian coast to begin rebuilding what the BETA left. There is almost nothing left. The survey teams send back photographs of empty cities, and refugees in the camps line up to see them.",
     [("We are coming home.", "add_war_support = 0.05")], None),

    # Australia
    (21, "OSE", "ose_eco", "GFX_mvlv_start_good",
     "The Factory of Humanity",
     "With Asia lost and Europe in exile, Australia has become one of the last places on Earth where factories run without the sound of artillery. Ships from a dozen nations wait off Sydney to load TSF parts, ammunition and grain. A newspaper has called the country \"the factory of humanity\", and the name has stuck.",
     [("Then let us build.", "add_political_power = 50")], None),
    (22, "OSE", "ose_war3_1", "GFX_mvlv_shireibu",
     "The Labour Camps",
     "The Semi-Forced Labour Law has filled the factories, but reports from the refugee work camps are grim: twelve-hour shifts, crowded barracks, and pay that barely covers food. A union in Melbourne has called a strike in solidarity.",
     [("Production comes first.", "add_stability = -0.04\n\t\tadd_political_power = 25"),
      ("Improve conditions in the camps.", "add_political_power = -50\n\t\tadd_stability = 0.03")], None),
    (23, "OSE", "ose_eco2_14", "GFX_mvlv_start_good",
     "A New Homeland",
     "The first refugee families have been granted full citizenship today. Many of them have not had a country since the BETA crossed the Himalayas. At the ceremony in Canberra an old woman from Calcutta held her new passport above her head and the hall stood up.",
     [("Welcome home.", "add_stability = 0.05\n\t\tadd_manpower = 20000")], None),
    (24, "OSE", "ose_war3_4", "GFX_mvlv_xfj_project",
     "Australian Wings",
     "The first TSF to come off an Australian line has passed its acceptance trials. It is a licensed design with local improvements, and the test pilots say it handles better in the heat of the north than any import.",
     [("Put it into service.", "army_experience = 15")], None),

    # Russia
    (31, "SOV", "SOV_move_industry_to_urals_rs", "GFX_mvlv_shireibu",
     "Across the Strait",
     "The last trains of machinery have crossed into Alaska. The workers who followed them live in tents on land the Soviet Union leases from the Americans. Party officials call it a temporary relocation. No one in the camps believes them.",
     [("The Motherland will be reclaimed.", "add_war_support = 0.04"),
      ("We must make the best of Alaska.", "add_political_power = 50")], None),
    (32, "SOV", "SOV_tranformation_of_nature_rs", "GFX_mvlv_shirei",
     "Facility 19",
     "The research facility on the Kamchatka coast has received its first live BETA specimens. Its staff answer only to the Central Committee, and their reports do not mention what happens to the specimens afterwards. Or to the volunteers.",
     [("Results are what matter.", "add_political_power = 50\n\t\tadd_stability = -0.02")], None),
    (33, "SOV", "SOV_rs19", "GFX_mvlv_shirei",
     "The Remnants of Alternative III",
     "Files from the closed Alternative III program have been moved to the Central Military Council. They describe the ESP-gifted children raised to read the BETA's minds, and the program that was abandoned when the readings came back empty. Some of those children are still alive, and still in uniform.",
     [("Their gifts must not go to waste.", "army_experience = 20\n\t\tadd_stability = -0.03"),
      ("Let them go.", "add_stability = 0.03\n\t\tadd_political_power = -25")], None),
    (34, "SOV", "SOV_main", "GFX_mvlv_hive_capitulation",
     "Towards the Motherland",
     "The Supreme Soviet has formally adopted the plan to retake the Soviet homeland. Posters of Moscow before the war have gone up in every barracks in Alaska. For the soldiers born in exile, it is the first time they have seen it.",
     [("Za Rodinu!", "add_war_support = 0.05\n\t\tarmy_experience = 10")], 3),

    # South American Confederacy
    (41, "SOA", "SOA_The_Savior_is_Here", "GFX_mvlv_un_shireibu",
     "Far from the Front",
     "In Buenos Aires the cafes are full and the trams run on time. The BETA war is something seen on the evening news. A visiting European minister remarked that he had forgotten what a city without blackout curtains looked like.",
     [("Let them see what peace looks like.", "add_stability = 0.03")], None),
    (42, "SOA", "SOA_UN_Volunteer_Mission", "GFX_mvlv_un_shireibu",
     "Volunteers for the Front",
     "Thousands have answered the call for volunteers to serve with UN forces overseas. Recruiting offices in Rio and Santiago are turning people away. Most of the volunteers have never seen a BETA. All of them will.",
     [("Send them with our blessing.", "army_experience = 20\n\t\tadd_manpower = -5000")], None),
    (43, "SOA", "SOA_Ready_for_independence", "GFX_mvlv_start_good",
     "Our Own Path",
     "The Confederacy has announced that it will set its own defense policy, without waiting for permission from Washington. The American ambassador has asked for a meeting. The President has told him there is a queue.",
     [("We answer to our own people.", "add_political_power = 75\n\t\tadd_stability = 0.02")], None),
    (44, "SOA", "SOA_Unity", "GFX_mvlv_shireibu",
     "Storm Over the Confederacy",
     "With the war finally on their doorstep, the member states of the Confederacy are arguing over who should carry the weight. A senator from Chile told the assembly that a ship in a storm cannot afford two captains.",
     [("Unite under one command.", "add_political_power = -50\n\t\tadd_war_support = 0.05")], None),

    # Eastern European Socialist Alliance
    (51, "EEA", "EEA_P_1", "GFX_mvlv_shireibu",
     "The Alliance Reorganized",
     "The remnants of the Warsaw Pact armies have been folded into a single command. East German pilots, Polish engineers and Czech artillerymen now share barracks on the Arctic front. The Stasi has asked for an office in every one of them.",
     [("Grant the request.", "add_stability = 0.03\n\t\tadd_political_power = 25"),
      ("Keep the secret police out of the army.", "army_experience = 15\n\t\tadd_stability = -0.02")], None),
    (52, "EEA", "EEA_P_6_AA", "GFX_mvlv_xfj_project",
     "The Iron Girl",
     "A young pilot of the 666th TSF Squadron has become a national hero after holding a breach on the Oder line alone for eleven minutes. The newspapers have named her the Iron Girl. She has asked them to stop.",
     [("Make her a symbol.", "add_war_support = 0.05"),
      ("Let her fly.", "army_experience = 15")], None),
    (53, "EEA", "EEA_P_8_A", "GFX_mvlv_start_good",
     "One Germany",
     "In a ceremony broadcast to both halves of a divided people, the leaders of East and West Germany have signed the act of reunification. There is no Berlin to celebrate in. They held it in a hangar instead, beneath the wings of a Tactical Surface Fighter.",
     [("Einigkeit und Recht und Freiheit.", "add_stability = 0.05\n\t\tadd_political_power = 50")], 4),
    (54, "EEA", "EEA_P_8_B", "GFX_mvlv_shireibu",
     "Under the Red Flag",
     "The Alliance has reaffirmed its loyalty to Moscow-in-exile. Soviet advisers will take up positions on every general staff. In the barracks, a joke about which way the advisers will run when the BETA come has already been banned.",
     [("For socialism.", "add_political_power = 50\n\t\tadd_stability = -0.02")], None),

    # Canada
    (61, "CAN", "CAN_Bring_back_refugees", "GFX_mvlv_start_good",
     "Coming Home",
     "The first ships carrying Canadians home from the refugee camps in Britain have docked at Halifax. Many of them fled in 1974, when the Americans used nuclear weapons to stop the BETA landing at Athabasca. They are coming back to farms that will not grow anything for years.",
     [("Every hand will be needed.", "add_manpower = 15000\n\t\tadd_stability = 0.02")], None),
    (62, "CAN", "CAN_French_Canadian_Union", "GFX_mvlv_un_shireibu",
     "The French-Canadian Union",
     "France's government-in-exile and Canada have signed an act of union. Quebec is overjoyed. Alberta is not. In Ottawa, a member of parliament asked whether anyone had checked what the West thought of it.",
     [("Vive l'Union!", "add_political_power = 50\n\t\tadd_stability = -0.02\n\t\tset_cosmetic_tag = CAN_FRANCO")], None),
    (63, "CAN", "CAN_Cleansed_land", "GFX_mvlv_shireibu",
     "The Dead Lands",
     "Survey teams have returned from the zone poisoned by the nuclear strikes on the BETA landing at Athabasca in 1974. Nothing grows. Compasses spin. The scientists say it may be decades before the land recovers.",
     [("We will reclaim it, however long it takes.", "add_war_support = 0.03")], None),
    (64, "CAN", "CAN_Participation_in_Project_Prominence", "GFX_mvlv_xfj_project",
     "Project Prominence",
     "Canadian engineers have joined Project Prominence, the multinational program to improve TSF designs by sharing technology across the blocs. At Yukon Base, test pilots from rival nations share the same hangar.",
     [("Learn everything we can.", "army_experience = 20")], None),
]

# (id, title, desc, option)
NEWS = [
    (1, "A True European Union",
     "The governments of Western and Eastern Europe have signed a treaty ending the division of the continent. Both blocs lost their homelands to the BETA, and both now pledge their remaining armies to a single European command.",
     "Europe stands as one."),
    (2, "The Jakarta Accord",
     "The member states of COSEAN have merged their armies and economies into a single war effort. Southeast Asia is now the front line against the Original Hive, and its leaders have chosen to face it together.",
     "A new power in Asia."),
    (3, "The Soviet Union Turns West",
     "Moscow-in-exile has announced a long-term plan to retake the Soviet homeland from the BETA. Observers in Washington and Brussels are asking whether the Soviet army in Alaska can really reach the Urals, and what it will want when it gets there.",
     "Bold words from Alaska."),
    (6, "A Fourth-Generation TSF",
     "Engineers in [FROM.GetNameDef] have completed the first fourth-generation Tactical Surface Fighter. Its capabilities are classified, but test pilots who have flown it say nothing else comes close.",
     "The arms race continues."),
    (4, "Germany Reunified",
     "For the first time since 1945, Germany is one country. There is no German soil left to stand on, so the ceremony took place in a hangar on the Arctic front. Both anthems were played. Few in the hangar knew the words to either.",
     "History, made in exile."),
]


# Hidden watcher events: the first country to meet the trigger sends a world
# news event to everyone. (id, trigger script, global flag, news id)
WATCHERS = [
    (102, "has_tech = MVLV_research_tsf_4_framework", "mvlv_flavor_fourth_gen_flag", 6),
]


# Country names set by the events above: tag -> (name, adjective)
COSMETIC = {
    "EUR_FEDERATION": ("European Federation", "European"),
    "GEU_UNION": ("Southeast Asian Union", "Southeast Asian"),
    "CAN_FRANCO": ("Franco-Canadian Union", "Franco-Canadian"),
}

# Event pictures from tools/event_pictures/scenes.py
PICTURES = {
    1: "ruined_city", 2: "war_room", 3: "war_room", 4: "hangar", 5: "treaty_hall", 6: "ruined_city",
    11: "refugee_camp", 12: "treaty_hall", 13: "factory_night", 14: "hive_horizon",
    21: "factory_night", 22: "refugee_camp", 23: "refugee_camp", 24: "hangar",
    31: "arctic_front", 32: "war_room", 33: "war_room", 34: "arctic_front",
    41: "ruined_city", 42: "hangar", 43: "treaty_hall", 44: "war_room",
    51: "arctic_front", 52: "arctic_front", 53: "treaty_hall", 54: "war_room",
    61: "refugee_camp", 62: "treaty_hall", 63: "hive_horizon", 64: "hangar",
}
NEWS_PICTURES = {1: "treaty_hall", 2: "treaty_hall", 3: "arctic_front", 4: "treaty_hall", 6: "hangar"}


def esc(s):
    return s.replace('"', '\\"')


def main():
    ev = ["add_namespace = mvlv_flavor", "add_namespace = mvlv_flavor_news", ""]
    loc = ["\ufeffl_english:", " # Story and world news events from the flavor pass"]
    for i, tag, focus, pic, title, desc, opts, news in STORY:
        eid = f"mvlv_flavor.{i}"
        ev += [
            f"# {tag}: {title}",
            "country_event = {",
            f"\tid = {eid}",
            f"\ttitle = {eid}.t",
            f"\tdesc = {eid}.d",
            f"\tpicture = GFX_mvlv_scene_{PICTURES[i]}" if i in PICTURES else f"\tpicture = {pic}",
            "\tfire_only_once = yes",
            "\ttrigger = {",
            f"\t\ttag = {tag}",
            f"\t\thas_completed_focus = {focus}",
            "\t}",
            "\tmean_time_to_happen = { days = 3 }",
        ]
        if news:
            ev += ["\timmediate = {", "\t\thidden_effect = {",
                   f"\t\t\tevery_country = {{ news_event = {{ id = mvlv_flavor_news.{news} days = 1 }} }}",
                   "\t\t}", "\t}"]
        loc += [f' {eid}.t:0 "{esc(title)}"', f' {eid}.d:0 "{esc(desc)}"']
        for n, (text, eff) in enumerate(opts):
            key = f"{eid}.{'abc'[n]}"
            ev += ["\toption = {", f"\t\tname = {key}"]
            if len(opts) > 1:
                ev += [f"\t\tai_chance = {{ factor = {3 if n == 0 else 1} }}"]
            ev += ["\t\t" + eff, "\t}"]
            loc.append(f' {key}:0 "{esc(text)}"')
        ev += ["}", ""]
    for i, trig, flag, news in WATCHERS:
        ev += [
            "country_event = {",
            f"\tid = mvlv_flavor.{i}",
            "\thidden = yes",
            "\tfire_only_once = yes",
            "\ttrigger = {",
            f"\t\tNOT = {{ has_global_flag = {flag} }}",
            "\t\tNOT = { tag = SRD }\n\t\tNOT = { tag = BET }",
            f"\t\t{trig}",
            "\t}",
            "\tmean_time_to_happen = { days = 2 }",
            "\timmediate = {",
            f"\t\tset_global_flag = {flag}",
            f"\t\tevery_country = {{ news_event = {{ id = mvlv_flavor_news.{news} days = 1 }} }}",
            "\t}",
            "}",
            "",
        ]
    for i, title, desc, opt in NEWS:
        eid = f"mvlv_flavor_news.{i}"
        ev += [
            "news_event = {",
            f"\tid = {eid}",
            f"\ttitle = {eid}.t",
            f"\tdesc = {eid}.d",
            f"\tpicture = GFX_mvlv_news_{NEWS_PICTURES.get(i, 'war_room')}",
            "\tis_triggered_only = yes",
            "\tmajor = yes",
            "\toption = {",
            f"\t\tname = {eid}.a",
            "\t}",
            "}",
            "",
        ]
        loc += [f' {eid}.t:0 "{esc(title)}"', f' {eid}.d:0 "{esc(desc)}"', f' {eid}.a:0 "{esc(opt)}"']
    loc.append(" # Country names set by these events")
    for tag, (name, adj) in COSMETIC.items():
        for ideo in ("democratic", "fascism", "communism", "neutrality"):
            loc += [f' {tag}_{ideo}:0 "{name}"', f' {tag}_{ideo}_DEF:0 "the {name}"']
        loc.append(f' {tag}_ADJ:0 "{adj}"')
    with open(os.path.join(ROOT, "events", "MVLV_flavor_events.txt"), "w", encoding="utf-8", newline="\n") as f:
        f.write("\n".join(ev))
    with open(os.path.join(ROOT, "localisation", "english", "replace", "MVLV_flavor_events_l_english.yml"),
              "w", encoding="utf-8", newline="\n") as f:
        f.write("\n".join(loc) + "\n")
    print(len(STORY), "story events,", len(NEWS), "news events")


if __name__ == "__main__":
    main()
