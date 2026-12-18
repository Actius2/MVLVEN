"""Generate the Refugee Liberation Front and Central American Coalition focus
trees and their ideas and text.

    python3 tools/loc/flavor_focus.py

Writes common/national_focus/MVLV_M01.txt, common/national_focus/MVLV_CEA.txt,
common/ideas/MVLV_flavor_ideas.txt and
localisation/english/replace/MVLV_flavor_focus_l_english.yml.
"""
import os

ROOT = os.path.normpath(os.path.join(os.path.dirname(__file__), "..", ".."))

# focus: id, icon, x, y, cost, prerequisites (list of lists = AND of ORs), mutually exclusive,
# reward script, name, description
M01 = dict(tag="M01", tree="RLF_focus_tree", focuses=[
    ("M01_seize_yukon", "GFX_goal_generic_major_war", 4, 0, 3, [], [],
     "add_political_power = 100\n\t\t\tadd_manpower = 5000",
     "Seize Yukon Base",
     "The base is ours. The world has ignored the refugees for twenty years. Now it will have to listen."),
    # military
    ("M01_steal_the_prototypes", "GFX_goal_generic_air_fighter", 1, 1, 3, [["M01_seize_yukon"]], [],
     "army_experience = 25\n\t\t\tadd_tech_bonus = { name = M01_steal_the_prototypes bonus = 1 uses = 1 category = MVLV_tsf_tech }",
     "Steal the Prototypes",
     "The hangars of Yukon Base hold the most advanced TSFs of a dozen nations. Their test data is worth more than the machines."),
    ("M01_guerrilla_cells", "GFX_goal_generic_special_forces", 0, 2, 5, [["M01_steal_the_prototypes"]], [],
     "add_ideas = M01_guerrilla_cells",
     "Guerrilla Cells",
     "We cannot win a stand-up fight. Small cells, hidden among the refugees, can strike anywhere and vanish."),
    ("M01_bait_the_beta", "GFX_goal_generic_attack_allies", 2, 2, 5, [["M01_steal_the_prototypes"]], [],
     "add_ideas = M01_bait_the_beta\n\t\t\tadd_stability = -0.05",
     "Bait the BETA",
     "The captured BETA specimens held at the base can be released. If the BETA hit the UN lines, the UN cannot hit us."),
    ("M01_hardliner_contacts", "GFX_goal_generic_intelligence_exchange", 1, 3, 5,
     [["M01_guerrilla_cells", "M01_bait_the_beta"]], [],
     "army_experience = 25\n\t\t\tadd_war_support = 0.05",
     "Contact the Soviet Hardliners",
     "Not everyone in Moscow-in-exile wants the war to end with the Americans holding the G-bomb. Some of them will quietly help anyone who weakens the UN."),
    # political
    ("M01_voice_of_the_camps", "GFX_goal_generic_propaganda", 4, 1, 3, [["M01_seize_yukon"]], [],
     "add_manpower = 15000\n\t\t\tadd_war_support = 0.05",
     "Voice of the Camps",
     "Broadcast our demands to every refugee camp in the world. The people the UN forgot will hear that someone is fighting for them."),
    ("M01_restorationist_pact", "GFX_goal_support_fascism", 3, 2, 5, [["M01_voice_of_the_camps"]],
     ["M01_secular_cause"],
     "add_ideas = M01_restorationist_zeal",
     "Pact with the Restorationists",
     "The Restorationists believe the BETA are God's judgment on humanity. Their beliefs are madness, but their followers are many and fearless."),
    ("M01_secular_cause", "GFX_goal_generic_national_unity", 5, 2, 5, [["M01_voice_of_the_camps"]],
     ["M01_restorationist_pact"],
     "add_stability = 0.15\n\t\t\tadd_political_power = 75",
     "A Secular Cause",
     "We are fighting for the refugees, not for a prophecy. Cut the Restorationists loose before they turn the movement into a cult."),
    ("M01_manifesto", "GFX_goal_generic_political_pressure", 4, 3, 5,
     [["M01_restorationist_pact", "M01_secular_cause"]], [],
     "add_political_power = 100\n\t\t\tadd_manpower = 10000",
     "The Yukon Manifesto",
     "Equal rights for refugees, a seat at the UN, and an end to the camps. The manifesto is short enough to fit on a leaflet, and it is spreading."),
    # supply
    ("M01_black_market", "GFX_goal_generic_dangerous_deal", 7, 1, 3, [["M01_seize_yukon"]], [],
     "add_ideas = M01_black_market",
     "Black Market Supply",
     "Smugglers who supply the refugee camps can also supply us, for the right price."),
    ("M01_raid_depots", "GFX_goal_generic_position_armies", 7, 2, 5, [["M01_black_market"]], [],
     "add_manpower = 10000\n\t\t\tarmy_experience = 15",
     "Raid the Supply Depots",
     "The UN supply depots along the Alaska Highway are lightly guarded. Every convoy we take is one the UN does not get."),
    ("M01_liberation_or_death", "GFX_goal_generic_major_war", 4, 4, 5,
     [["M01_hardliner_contacts"], ["M01_manifesto"], ["M01_raid_depots"]], [],
     "add_ideas = M01_liberation_or_death",
     "Liberation or Death",
     "There is no going back to the camps. Every fighter knows what the UN will do to them if we lose."),
])

CEA = dict(tag="CEA", tree="CEA_focus_tree", focuses=[
    ("CEA_coalition_charter", "GFX_goal_generic_national_unity", 6, 0, 5, [], [],
     "add_political_power = 75\n\t\t\tadd_stability = 0.05",
     "The Coalition Charter",
     "Mexico, the Central American republics and the Caribbean islands have bound themselves into a single coalition. Between the burned plains of North America and the safety of the South, they are the bridge that keeps the Americas together."),
    # industry
    ("CEA_rebuild_mexico_city", "GFX_goal_generic_construct_civ_factory", 2, 1, 7, [["CEA_coalition_charter"]], [],
     "277 = { add_extra_state_shared_building_slots = 2 add_building_construction = { type = industrial_complex level = 2 instant_build = yes } }",
     "Rebuild Mexico City",
     "The capital was flooded with refugees when the American heartland burned. Its factories can feed them, if they are rebuilt."),
    ("CEA_canal_zone_industry", "GFX_goal_generic_construct_infrastructure", 1, 2, 7, [["CEA_rebuild_mexico_city"]], [],
     "685 = { add_building_construction = { type = infrastructure level = 2 instant_build = yes } }\n\t\t\t304 = { add_extra_state_shared_building_slots = 1 add_building_construction = { type = industrial_complex level = 1 instant_build = yes } }",
     "Industrialize the Canal Zone",
     "Every ship between the Atlantic and the Pacific passes through Panama. Build the workshops and docks that will repair and supply them."),
    ("CEA_gulf_oil", "GFX_goal_generic_construction", 3, 2, 7, [["CEA_rebuild_mexico_city"]], [],
     "477 = { add_resource = { type = oil amount = 8 } }\n\t\t\t479 = { add_resource = { type = oil amount = 6 } }",
     "Gulf Oil",
     "The oil fields of Veracruz and Tamaulipas were neglected while the world burned. The war needs every barrel."),
    ("CEA_tsf_assembly", "GFX_goal_generic_construct_mil_factory", 2, 3, 7,
     [["CEA_canal_zone_industry", "CEA_gulf_oil"]], [],
     "277 = { add_extra_state_shared_building_slots = 2 add_building_construction = { type = arms_factory level = 2 instant_build = yes } }\n\t\t\tadd_tech_bonus = { name = CEA_tsf_assembly bonus = 0.5 uses = 2 category = MVLV_tsf_tech }",
     "TSF Assembly Lines",
     "Licensed TSF assembly in Mexico City will let the coalition equip its own squadrons instead of waiting for American surplus."),
    # diplomacy
    ("CEA_american_partnership", "GFX_goal_generic_improve_relations", 5, 1, 7, [["CEA_coalition_charter"]],
     ["CEA_independent_course"],
     "add_political_power = 50\n\t\t\tadd_ideas = CEA_american_partnership",
     "Partnership with Washington",
     "The United States is weakened, but it still holds the G-bomb and the largest economy left on Earth. Stand beside it."),
    ("CEA_independent_course", "GFX_goal_generic_neutrality_focus", 7, 1, 7, [["CEA_coalition_charter"]],
     ["CEA_american_partnership"],
     "add_stability = 0.1\n\t\t\tadd_ideas = CEA_independent_course",
     "An Independent Course",
     "For a century the region took orders from Washington. The coalition will make its own decisions now."),
    ("CEA_un_mandate", "GFX_goal_generic_major_alliance", 6, 2, 7,
     [["CEA_american_partnership", "CEA_independent_course"]], [],
     "add_political_power = 100\n\t\t\tarmy_experience = 15",
     "A UN Mandate",
     "Ask the Security Council to recognize the coalition as the guardian of the Caribbean and the canal."),
    ("CEA_caribbean_shield", "GFX_goal_generic_fortify_city", 6, 3, 7, [["CEA_un_mandate"]], [],
     "315 = { add_building_construction = { type = coastal_bunker level = 2 instant_build = yes province = { all_provinces = yes limit_to_coastal = yes } } }\n\t\t\t689 = { add_building_construction = { type = coastal_bunker level = 2 instant_build = yes province = { all_provinces = yes limit_to_coastal = yes } } }",
     "The Caribbean Shield",
     "Fortify Cuba and Jamaica. If the BETA ever come out of the sea, the islands will be the first line."),
    # refugees
    ("CEA_camp_administration", "GFX_goal_generic_consumer_goods", 10, 1, 7, [["CEA_coalition_charter"]], [],
     "add_stability = 0.05\n\t\t\tadd_political_power = -25",
     "Camp Administration",
     "Hundreds of thousands of North American refugees live in camps along the northern border. Give the camps councils, schools and clinics."),
    ("CEA_naturalization", "GFX_goal_generic_scientific_exchange", 9, 2, 7, [["CEA_camp_administration"]],
     ["CEA_refugee_regiments"],
     "add_stability = 0.1\n\t\t\tadd_manpower = 30000",
     "Naturalization",
     "Offer citizenship to any refugee who wants it. They will stop being guests and start being neighbors."),
    ("CEA_refugee_regiments", "GFX_goal_generic_allies_build_infantry", 11, 2, 7, [["CEA_camp_administration"]],
     ["CEA_naturalization"],
     "add_manpower = 60000\n\t\t\tadd_stability = -0.05",
     "Refugee Regiments",
     "Many of the refugees are veterans of the American army. Put them back in uniform."),
    ("CEA_hearts_and_minds", "GFX_goal_generic_propaganda", 10, 3, 7,
     [["CEA_naturalization", "CEA_refugee_regiments"]], [],
     "add_war_support = 0.1",
     "One People of the Americas",
     "North, Central and South: the BETA will not care where we were born. Neither will we."),
    # military
    ("CEA_coastal_patrols", "GFX_goal_generic_navy_doctrines_tactics", 13, 1, 7, [["CEA_coalition_charter"]], [],
     "navy_experience = 25",
     "Coastal Patrols",
     "Smugglers, pirates and refugee boats crowd the Gulf. The navy needs to know what is out there."),
    ("CEA_tsf_squadrons", "GFX_goal_generic_air_fighter", 13, 2, 7, [["CEA_coastal_patrols"]], [],
     "army_experience = 25\n\t\t\tadd_tech_bonus = { name = CEA_tsf_squadrons bonus = 0.5 uses = 1 category = MVLV_tsf_tech }",
     "Coalition TSF Squadrons",
     "Form the coalition's first TSF squadrons from pilots trained in the United States."),
    ("CEA_volunteers_for_the_front", "GFX_goal_generic_military_sphere", 12, 4, 7,
     [["CEA_tsf_squadrons"], ["CEA_hearts_and_minds"]], [],
     "add_ideas = CEA_volunteers\n\t\t\tarmy_experience = 25",
     "Volunteers for the Front",
     "The war will not wait for the coalition to be ready. Send volunteers to fight beside the UN."),
    ("CEA_arsenal_of_the_americas", "GFX_goal_generic_production2", 4, 5, 10,
     [["CEA_tsf_assembly"], ["CEA_caribbean_shield"]], [],
     "add_ideas = CEA_arsenal_of_the_americas",
     "Arsenal of the Americas",
     "With the United States still recovering, the coalition's factories will supply the war across both continents."),
])

IDEAS = [
    ("M01_guerrilla_cells", "Guerrilla Cells", "Our fighters hide among the refugees and strike where the UN is weakest.",
     "army_attack_factor = 0.1\n\t\t\t\tarmy_org_factor = 0.1"),
    ("M01_bait_the_beta", "BETA as a Weapon", "Released BETA specimens are drawing UN forces away from us.",
     "army_core_defence_factor = 0.15\n\t\t\t\tarmy_defence_factor = 0.05"),
    ("M01_restorationist_zeal", "Restorationist Zeal", "The Restorationists fight without fear, convinced that death in battle is judgment fulfilled.",
     "army_morale_factor = 0.2\n\t\t\t\tconscription = 0.02\n\t\t\t\tstability_factor = -0.1"),
    ("M01_black_market", "Black Market Supply", "Smugglers keep us supplied, at a price.",
     "political_power_gain = -0.1\n\t\t\t\tsupply_consumption_factor = -0.15"),
    ("M01_liberation_or_death", "Liberation or Death", "There is no surrender. There is no going back.",
     "army_attack_factor = 0.1\n\t\t\t\tarmy_defence_factor = 0.1\n\t\t\t\twar_support_factor = 0.2"),
    ("CEA_american_partnership", "Partnership with Washington", "American advisers and credit support the coalition's war effort.",
     "production_factory_max_efficiency_factor = 0.05\n\t\t\t\tresearch_speed_factor = 0.05"),
    ("CEA_independent_course", "An Independent Course", "The coalition answers to its own people.",
     "stability_factor = 0.05\n\t\t\t\tpolitical_power_gain = 0.15"),
    ("CEA_volunteers", "Volunteers of the Coalition", "Coalition volunteers serve with UN forces overseas.",
     "experience_gain_army = 0.1\n\t\t\t\tconscription = 0.01"),
    ("CEA_arsenal_of_the_americas", "Arsenal of the Americas", "The coalition's factories run day and night for the war.",
     "industrial_capacity_factory = 0.1\n\t\t\t\tproduction_speed_arms_factory_factor = 0.1"),
]


def esc(s):
    return s.replace('"', '\\"')


def tree(spec, cont=(10, 8)):
    out = [f"focus_tree = {{", f"\tid = {spec['tree']}", "\tcountry = {", "\t\tfactor = 0",
           "\t\tmodifier = {", "\t\t\tadd = 100", f"\t\t\ttag = {spec['tag']}", "\t\t}", "\t}",
           "\tdefault = no", "\treset_on_civilwar = no",
           f"\tcontinuous_focus_position = {{ x = {cont[0] * 100} y = {cont[1] * 100} }}", ""]
    loc = []
    for fid, icon, x, y, cost, prereq, mutex, reward, name, desc in spec["focuses"]:
        out += ["\tfocus = {", f"\t\tid = {fid}", f"\t\ticon = {icon}", f"\t\tx = {x}", f"\t\ty = {y}",
                f"\t\tcost = {cost}"]
        for group in prereq:
            out.append("\t\tprerequisite = { " + " ".join(f"focus = {g}" for g in group) + " }")
        if mutex:
            out.append("\t\tmutually_exclusive = { " + " ".join(f"focus = {g}" for g in mutex) + " }")
        out += ["\t\tavailable_if_capitulated = yes" if spec["tag"] == "M01" else "\t\tavailable_if_capitulated = no",
                "\t\tcompletion_reward = {", "\t\t\t" + reward, "\t\t}",
                "\t\tai_will_do = { factor = 10 }", "\t}", ""]
        loc += [f' {fid}:0 "{esc(name)}"', f' {fid}_desc:0 "{esc(desc)}"']
    out.append("}")
    return "\n".join(out) + "\n", loc


def main():
    loc = ["\ufeffl_english:", " # Focus trees for the Refugee Liberation Front and the Central American Coalition"]
    for spec, path, cont in ((M01, "MVLV_M01.txt", (10, 6)), (CEA, "MVLV_CEA.txt", (16, 6))):
        text, l = tree(spec, cont)
        with open(os.path.join(ROOT, "common", "national_focus", path), "w", encoding="utf-8", newline="\n") as f:
            f.write(text)
        loc += l
    ideas = ["ideas = {", "\tcountry = {"]
    for iid, name, desc, mods in IDEAS:
        ideas += [f"\t\t{iid} = {{", "\t\t\tallowed = { always = no }", "\t\t\tpicture = generic_morale_bonus",
                  "\t\t\tmodifier = {", "\t\t\t\t" + mods, "\t\t\t}", "\t\t}"]
        loc += [f' {iid}:0 "{esc(name)}"', f' {iid}_desc:0 "{esc(desc)}"']
    ideas += ["\t}", "}"]
    with open(os.path.join(ROOT, "common", "ideas", "MVLV_flavor_ideas.txt"), "w", encoding="utf-8", newline="\n") as f:
        f.write("\n".join(ideas) + "\n")
    with open(os.path.join(ROOT, "localisation", "english", "replace", "MVLV_flavor_focus_l_english.yml"),
              "w", encoding="utf-8", newline="\n") as f:
        f.write("\n".join(loc) + "\n")
    print(len(M01["focuses"]), "RLF focuses,", len(CEA["focuses"]), "CEA focuses,", len(IDEAS), "ideas")


if __name__ == "__main__":
    main()
