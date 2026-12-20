"""Generate the canon timeline events (Alternative IV vs V, Total Eclipse,
Schwarzesmarken, hive liberations, homecomings, the post-Ouka world, the BETA
side and the thinner nations).

    python3 tools/loc/canon_events.py

Writes:
    events/MVLV_canon_events.txt
    common/ideas/MVLV_canon_ideas.txt
    common/scripted_triggers/MVLV_canon_triggers.txt
    localisation/english/replace/MVLV_canon_events_l_english.yml

Dated beats follow the BETAverse timeline. A dated beat only fires if the world
still looks like canon at that date (the countries involved exist, Yukon is in
UN hands, and so on), so a game that has gone off the rails does not get news
about things that cannot have happened.

World news is sent by one hidden "watcher" event. The watcher is the UN, or the
United States if the UN is gone, or Japan if both are gone (mvlv_canon_watcher).
"""
import os

ROOT = os.path.normpath(os.path.join(os.path.dirname(__file__), "..", ".."))

NOT_BETA = "NOT = { mvlv_is_beta_tag = yes }\n\t\t\tNOT = { tag = SRD }"
OUKA_NOT_DONE = "NOT = { has_global_flag = MVLV_ouka_end_flag }"


def after_ouka(days):
    return f"has_global_flag = {{ flag = MVLV_ouka_end_flag days > {days} }}"


# ---------------------------------------------------------------------------
# Ideas granted by these events: (key, name, desc, modifier lines)
IDEAS = [
    ("mvlv_canon_homecoming", "Homecoming",
     "Our people are walking back into a city they were told they would never see again.",
     ["stability_factor = 0.05", "war_support_factor = 0.05"]),
    ("mvlv_canon_deadline", "The Forty-Day Deadline",
     "The Security Council has given Alternative IV until Christmas Eve. Every laboratory at Yokohama is working through the night.",
     ["research_speed_factor = 0.05", "stability_factor = -0.03"]),
    ("mvlv_canon_al5_mandate", "Alternative V Mandate",
     "The Security Council has handed the future of the species to Washington. Budgets, shipyards and launch sites are ours to command.",
     ["research_speed_factor = 0.05", "political_power_gain = 0.15", "production_speed_buildings_factor = 0.05"]),
    ("mvlv_canon_al4_discredited", "Alternative IV Discredited",
     "Yokohama missed its deadline. Member states are pulling their liaison officers and their money.",
     ["political_power_gain = -0.15", "stability_factor = -0.05"]),
    ("mvlv_canon_xfj_program", "XFJ Program",
     "Japanese and American engineers are rebuilding the Type-94 at Yukon. Whatever comes out will feed straight into our own production lines.",
     ["research_speed_factor = 0.03"]),
    ("mvlv_canon_shiranui_second", "Shiranui Second",
     "The XFJ-01a has proven itself at Yukon and in Kamchatka. Our pilots are learning what a modernised Type-94 can really do.",
     ["experience_gain_army_factor = 0.1", "army_org_factor = 0.03"]),
    ("mvlv_canon_prominence", "Project PROMINENCE",
     "Test pilots and engineers from a dozen nations share one base, one airfield and one cafeteria in the Yukon.",
     ["research_speed_factor = 0.02", "political_power_gain = 0.05"]),
    ("mvlv_canon_refugee_return", "The Long Road Home",
     "Refugee convoys are heading back into lands nobody has farmed in a generation.",
     ["production_speed_buildings_factor = 0.05", "monthly_population = 0.1", "stability_factor = 0.03"]),
]

# ---------------------------------------------------------------------------
# World news: (id, trigger lines, picture, title, desc, option, extra immediate effects)
NEWS = [
    # Total Eclipse and the TSF race
    (1, ["date > 2000.5.10", "country_exists = EUR"], "hangar",
     "Typhoons Over the Front",
     "The EF-2000 Typhoon has flown its first combat sorties with the Cerberus Battalion on the European front. The new European fighter is fast, heavily armed and built for close combat with Grappler and Destroyer class alike. Washington's observers are said to be studying the gun-camera footage frame by frame.",
     "Europe has a third-generation fighter of its own.", []),
    (2, ["date > 2000.9.1", "country_exists = UNI", "791 = { is_controlled_by = UNI }"], "hangar",
     "Project PROMINENCE",
     "The United Nations has opened Project PROMINENCE at its base in the Yukon. Test squadrons from East and West will share one airfield to develop and trial new TSFs together. Diplomats call it the first real step toward a common human arsenal. The pilots call it the strangest posting on Earth.",
     "Rivals on one runway.",
     ["UNI = { add_timed_idea = { idea = mvlv_canon_prominence days = 730 } }"]),
    (3, ["date > 2001.3.14", "country_exists = USA"], "hangar",
     "The F-22A Raptor Enters Service",
     "The United States Army has declared its F-22A Raptor operational. It is a fourth-generation stealth TSF, and critics have noticed that stealth is of little use against the BETA. Its real purpose, they say, is to fight other humans after the war.",
     "Who is it really meant for?", []),
    (4, ["date > 2001.8.5", "country_exists = SOV", "country_exists = UNI", "791 = { is_controlled_by = UNI }"], "arctic_front",
     "PROMINENCE Goes to Kamchatka",
     "Test squadrons from Yukon Base have been flown to the Kamchatka front to trial their machines in live combat alongside the Soviet Army. The Evensk Hive has grown fast this year, and Moscow is glad of any help it can get.",
     "Live fire trials on the Kamchatka Line.", []),
    (5, ["date > 2001.8.28", "country_exists = JAP", "has_global_flag = mvlv_canon_xfj_flag"], "hangar",
     "XFJ-01a Shiranui Second Unveiled",
     "Japan and Boeing have unveiled the XFJ-01a Shiranui Second, a heavily modernised Type-94. Its performance in Kamchatka has silenced many of the program's critics in Tokyo. Some are already calling it a 3.5th-generation fighter.",
     "Japan's old fighter has new teeth.",
     ["JAP = { add_timed_idea = { idea = mvlv_canon_shiranui_second days = 365 } }"]),
    (6, ["OR = { country_exists = M01 791 = { is_controlled_by = M01 } }"], "ruined_city",
     "Terror at Yukon Base",
     "Yukon Base has been attacked from within. Members of the Refugee Liberation Front, helped by fanatics of the Christian Restorationist movement, seized parts of the base and released captive BETA from its research pens. Pilots from a dozen nations fought side by side to retake it. Investigators want to know how the attackers got through UN security.",
     "Humanity's worst enemy is sometimes humanity.", []),

    # Alternative IV vs V
    (11, ["date > 2001.6.1", "country_exists = UNI", OUKA_NOT_DONE], "treaty_hall",
     "The Security Council Reviews Alternative IV",
     "Behind closed doors, the UN Security Council has begun a review of Alternative IV. After years of secret funding, Yokohama has still not produced the results it promised. The American delegation is asking openly whether it is time to move to Alternative V.",
     "Yokohama is running out of time.", []),
    (12, ["date > 2001.12.24", "country_exists = UNI", OUKA_NOT_DONE,
          "OR = { UNI = { has_completed_focus = UNI_00_unit } has_global_flag = yokohama_event_flag }",
          "NOT = { has_global_flag = mvlv_canon_al5_adopted }"], "treaty_hall",
     "Alternative IV Survives the Deadline",
     "The Security Council deadline has passed and Alternative IV is still standing. Yokohama has delivered enough, from the XM3 operating system to the intelligence behind Operation Kou-21, that the motion to replace it failed. The Alternative V faction has not given up, but for now humanity's hope remains on Earth.",
     "The gamble at Yokohama continues.", []),
    (13, ["date > 2001.12.24", "country_exists = UNI", OUKA_NOT_DONE,
          "NOT = { UNI = { has_completed_focus = UNI_00_unit } }",
          "NOT = { has_global_flag = yokohama_event_flag }"], "treaty_hall",
     "Alternative V Adopted",
     "The Security Council has ended Alternative IV and adopted Alternative V. A fleet of colony ships will carry a hundred thousand chosen people from Lagrange points to a new world. Everyone left behind will fight on under a plan to saturate the hives with G-bombs. The vote was not unanimous. Nobody expected it to be.",
     "Ten billion people have just been told they are expendable.",
     ["set_global_flag = mvlv_canon_al5_adopted",
      "if = { limit = { country_exists = USA } USA = { add_timed_idea = { idea = mvlv_canon_al5_mandate days = 365 } } }",
      "UNI = { add_timed_idea = { idea = mvlv_canon_al4_discredited days = 180 } }"]),
    (14, ["has_global_flag = { flag = mvlv_canon_al5_adopted days > 90 }", "country_exists = USA"], "factory_night",
     "The Exodus Fleet",
     "In orbit, the first hulls of the Alternative V exodus fleet are taking shape. The passenger lists are secret. In refugee camps across the world, rumours about who has been chosen are causing riots.",
     "Not everyone has a ticket.", []),
    (15, ["has_global_flag = { flag = mvlv_canon_al5_adopted days > 180 }", "country_exists = USA"], "hive_horizon",
     "The Saturation Doctrine",
     "Planners have published the second half of Alternative V: once the fleet leaves, the hives will be destroyed with mass G-bomb strikes. Scientists who studied Yokohama warn that the gravity anomalies could raise sea levels and leave half of Eurasia a desert. The plan's authors say there is no other choice.",
     "Victory, at any price.", []),

    # Post-Ouka world
    (21, [after_ouka(5)], "hive_horizon",
     "The Morning After Ouka",
     "The Original Hive at Kashgar has gone silent. BETA across Eurasia are milling about, slowly and without purpose, and for the first time in almost thirty years front-line commanders are asking what to do with the initiative. Nobody knows how long the silence will last.",
     "Humanity has won a battle. Has it won the war?", []),
    (22, [after_ouka(60)], "hive_horizon",
     "The Moon Still Watches",
     "Astronomers report that the lunar hives are as active as ever. The BETA on Earth may have lost their command, but something on the Moon is still issuing orders, and no human weapon can reach it.",
     "The war is not over.", []),
    (23, [after_ouka(120)], "refugee_camp",
     "The Long Road Home",
     "The first refugee convoys have crossed back into Eurasia. Most of the people in them have never seen their families' homeland. They are going back to cities with no roofs, fields full of BETA bones and water that has to be tested before it is drunk.",
     "Home is a direction, not a place.",
     ["every_country = { limit = { " + NOT_BETA.replace("\n\t\t\t", " ") + " has_war_with = BET } add_timed_idea = { idea = mvlv_canon_refugee_return days = 365 } }"]),
    (24, [after_ouka(200), "country_exists = USA", "country_exists = UNI"], "treaty_hall",
     "Who Owns the Hives?",
     "The fight over what is left inside the hives has moved from the battlefield to the Security Council. The G-element reserves in Kashgar and the other hives are worth more than any oil field. The United States wants them in American custody. Most of the world wants them under UN control. Neither side is likely to back down.",
     "The next war may be fought over the spoils of this one.", []),
]

# ---------------------------------------------------------------------------
# Country events: (id, trigger lines, picture, title, desc, [(option, effect)])
STORY = [
    # Total Eclipse and the TSF race
    (1, ["tag = SOV", "date > 1999.12.1"], "hangar",
     "The Berkut Flies",
     "Sukhoi has rolled out the Su-47 Berkut, a forward-swept TSF built for close combat on the eastern front. The design bureau wants it in production. The General Staff wants to know how many Su-27s it will cost.",
     [("Build it.", "army_experience = 10\n\t\tadd_political_power = -25"),
      ("Keep it as a testbed.", "add_political_power = 25")]),
    (2, ["tag = USA", "date > 2000.1.15"], "hangar",
     "The Phoenix Initiative",
     "The Navy's Phoenix Initiative will refit the F-14 Tomcat with Phoenix long-range missiles to strike BETA swarms before they close. The Army calls it a waste of money. The Navy points out that its carriers are the ones defending the Pacific.",
     [("Fund the Navy.", "navy_experience = 15"),
      ("The Army comes first.", "army_experience = 15")]),
    (3, ["tag = SOV", "date > 2000.3.1"], "arctic_front",
     "The Kamchatka Line Holds",
     "Soviet forces on Kamchatka have counterattacked out of their trenches and pushed the BETA back from the coast. It is a small victory on a long front, but it is the first good news from the Far East in months.",
     [("Press the advantage.", "add_war_support = 0.04"),
      ("Dig in deeper.", "add_stability = 0.03")]),
    (4, ["tag = JAP", "date > 2000.10.15", "country_exists = USA"], "war_room",
     "The XFJ Program",
     "Japan's own next-generation TSF is years behind schedule. Boeing has offered to help modernise the Type-94 Shiranui at the UN's Yukon test base. The Imperial Army's engineers are proud and do not want American help. The front line cannot wait for their pride.",
     [("Accept the joint program.", "add_timed_idea = { idea = mvlv_canon_xfj_program days = 730 }\n\t\tset_global_flag = mvlv_canon_xfj_flag\n\t\tadd_political_power = -25"),
      ("Japanese fighters, built by Japanese hands.", "add_political_power = 50\n\t\tadd_war_support = 0.02")]),
    (5, ["tag = JAP", "date > 2000.12.1"], "hangar",
     "The Takemikazuchi",
     "The first Type-00 Takemikazuchi has been delivered to the Imperial Royal Guard. It is beautiful, very expensive and almost impossible to maintain. The Imperial Army has noticed that the Guard is getting the best machines while its own pilots fly Type-94s.",
     [("The Shogun's guard deserves the best.", "add_stability = 0.03"),
      ("Every pilot matters equally.", "army_experience = 10\n\t\tadd_political_power = -25")]),
    (6, ["tag = JAP", "date > 2001.5.10", "has_global_flag = mvlv_canon_xfj_flag",
         "791 = { is_controlled_by = UNI }"], "hangar",
     "Argos Test Squadron",
     "Lieutenant Yui Takamura of the Imperial Royal Guard has reached Yukon Base to lead Japan's part of the XFJ Program. Her American test pilot, Yuuya Bridges, is half Japanese and wants nothing to do with Japan. The engineers are already placing bets on who will break first.",
     [("They will learn to fly together.", "army_experience = 5\n\t\tadd_political_power = 25")]),
    (7, ["tag = SOV", "date > 2001.8.19", "country_exists = UNI", "791 = { is_controlled_by = UNI }"], "arctic_front",
     "The Ц-04 Incident",
     "A frontline supply base on Kamchatka was overrun during the joint trials. Foreign test pilots were caught on the ground. Survivors say some Soviet units on the base had orders that nobody else knew about. The UN wants answers, and the Politburo would prefer not to give any.",
     [("Blame the BETA. Say nothing more.", "add_political_power = 50\n\t\tadd_stability = -0.02"),
      ("Cooperate with the UN inquiry.", "add_political_power = -50\n\t\tadd_stability = 0.04")]),

    # Alternative IV vs V
    (11, ["tag = USA", "date > 2001.10.1", "country_exists = UNI", OUKA_NOT_DONE], "war_room",
     "The Alternative V Lobby",
     "Our delegation to the Security Council reports that Alternative IV will miss its targets. The Alternative V faction in Washington wants us to force a vote now. Others in the administration warn that if we force it, the rest of the world will never forgive us.",
     [("Press the Council. Humanity needs a lifeboat.", "add_political_power = 75\n\t\tset_global_flag = mvlv_canon_al5_pushed"),
      ("Let Yokohama have its chance.", "add_stability = 0.04")]),
    (12, ["tag = UNI", "date > 2001.11.15", OUKA_NOT_DONE], "war_room",
     "Forty Days",
     "The Security Council has set Christmas Eve as the final deadline for Alternative IV. If Yokohama has nothing to show by then, the program will be shut down and Alternative V will take its place. The Vice Director has cancelled all leave.",
     [("Every hour counts.", "add_timed_idea = { idea = mvlv_canon_deadline days = 40 }")]),

    # Schwarzesmarken memories
    (21, ["tag = EEA", "date > 1999.10.1"], "ruined_city",
     "The 666th, Remembered",
     "A small exhibition in a refugee town has put on display the black wolf insignia of the 666th TSF Squadron, the Schwarzesmarken of the old National People's Army. In 1983 Captain Irisdina Bernhard's squadron flew the missions nobody else would, and turned against the Stasi when it mattered. Veterans have travelled for days to see it.",
     [("Honour them openly.", "add_war_support = 0.03\n\t\tadd_political_power = -25"),
      ("Keep politics out of it.", "add_stability = 0.02")]),
    (22, ["tag = EEA", "date > 2000.4.1"], "war_room",
     "The Stasi Files",
     "Archivists have found crates of old Stasi files, including records of the Werewolf Battalion, the secret police's own TSF unit. Some of the people named in them now hold office in the Alliance. Publishing them would be honest. It would also tear the government apart.",
     [("Open the archives.", "add_stability = -0.04\n\t\tadd_political_power = 75"),
      ("Seal them for fifty years.", "add_stability = 0.03\n\t\tadd_political_power = -25")]),
    (23, ["tag = EUR", "date > 2000.7.1", "country_exists = EEA"], "war_room",
     "Wolves in the West",
     "A former pilot of the East German 666th Squadron has been invited to lecture at the EU's staff college. Some West German officers have objected. Most of the students do not care which Germany he flew for. They want to know how his squadron survived 1983.",
     [("Let him teach.", "army_experience = 15\n\t\tadd_political_power = -25"),
      ("The East has its own academies.", "add_political_power = 25")]),

    # Thin nations
    (31, ["tag = AFR", "date > 1999.11.1"], "arctic_front",
     "The Suez Front",
     "The Suez Canal is the line between Africa and the BETA. Every year more refugees cross the Sinai, and every year the defensive line along the canal gets deeper. The Union's generals want more money for it. The finance ministry wants to know when it will end.",
     [("Fortify the canal.", "add_war_support = 0.03\n\t\tadd_political_power = -25"),
      ("Defend it with what we have.", "add_political_power = 25")]),
    (32, ["tag = AFR", "date > 2000.8.1"], "factory_night",
     "Feeding the World",
     "Africa's farms and factories now feed and arm much of the free world. Our ministers are asking why the Security Council still treats the Union as a junior partner when it depends on our grain.",
     [("Demand a permanent seat.", "add_political_power = 50\n\t\tadd_stability = -0.02"),
      ("Our strength speaks for itself.", "add_stability = 0.03")]),
    (33, ["tag = CHI", "date > 2000.2.1"], "treaty_hall",
     "The Taipei Compact",
     "The Unified Front between Beijing and Taipei has lasted longer than anyone thought it would. Old rivals sit in the same war cabinet in Taipei. Many officers still remember being trained to fight each other.",
     [("One China, one enemy.", "add_stability = 0.03"),
      ("Every faction keeps its own army.", "add_political_power = 50\n\t\tadd_stability = -0.02")]),
    (34, ["tag = CHI", "date > 2001.1.15", "country_exists = H16"], "hive_horizon",
     "The Lights of Chongqing",
     "Reconnaissance flights over Sichuan have photographed the Chongqing Hive at night. Its surface structures glow faintly with heat. Refugees who were born in the city have asked the government for copies of the photographs.",
     [("Release them. Let our people remember.", "add_war_support = 0.04"),
      ("They are military secrets.", "add_political_power = 25")]),

    # BETA side
    (41, ["tag = BET", "date > 1999.9.1"], "hive_horizon",
     "Directive Unchanged",
     "Resource extraction across the Eurasian landmass continues. Carbon-based disturbances persist along the edges of the mining zone. They are classed as a natural hazard and are being handled the way all hazards are: by sending more units.",
     [("Continue extraction.", "")]),
    (42, ["tag = BET", "date > 2000.6.1"], "hive_horizon",
     "Priority: Computation",
     "Analysis of destroyed units shows that most disturbances come from structures with high computing capacity. Their removal has been given higher priority. No other change to the directive is needed.",
     [("Prioritise computation nodes.", "")]),
    (43, ["tag = BET", "has_global_flag = mvlv_canon_any_hive_lost"], "hive_horizon",
     "Node Severed",
     "A mining facility has stopped answering. Its reaction core has been removed by the carbon-based disturbance. This has never happened before. The loss has been reported to the superior hive and a replacement has been scheduled.",
     [("Report to the superior.", "")]),
    (44, ["tag = BET", "country_exists = UNI", "UNI = { has_completed_focus = UNI_00_unit }"], "hive_horizon",
     "The Yokohama Signal",
     "A data stream of unusual structure is being received from the facility at Yokohama. It describes the disturbance in great detail, as if it were an organised system. The Original Hive is processing it.",
     [("Process the data.", "")]),
    (45, ["tag = BET", "has_global_flag = MVLV_ouka_end_flag"], "hive_horizon",
     "Answer from Above",
     "The Original Hive at Kashgar has fallen silent. Surface units on Earth are without coordination. A signal from the Moon has been received. The superior hive has acknowledged the loss and will issue new orders in time.",
     [("Await new orders.", "")]),
]

# ---------------------------------------------------------------------------
# Hive liberations: (n, tag, capital state, title, desc)
HIVES = [
    (0, "H00", 812, "Kashgar Is Silent",
     "The hive that started it all no longer answers. The BETA first landed at Kashgar in 1973, and for almost thirty years the Original Hive has commanded every BETA on Earth. Its monument is now a field of dead structures and a hole that goes deeper than anyone has measured."),
    (2, "H02", 416, "The Mashhad Hive Falls",
     "The Mashhad Hive, which took the heart of Iran, has been destroyed. For years its swarms threatened the roads to the Persian Gulf. Engineers are already surveying the old pilgrim routes for a supply road to the sea."),
    (3, "H03", 407, "Ural'sk Reclaimed",
     "The hive at Ural'sk on the steppe of western Kazakhstan has been destroyed. Its fall opens the gap between the Caspian Sea and the Urals, the old road between Europe and Asia."),
    (4, "H04", 214, "The Velsk Hive Falls",
     "The hive at Velsk in the northern forests of Russia has been destroyed. Its swarms held Moscow for years. The road from Arkhangelsk to the old capital is open for the first time since the evacuation."),
    (5, "H05", 206, "Minsk, Twenty Years On",
     "The Minsk Hive has been destroyed. In 1978 Operation Palaeologus made it the first hive humans ever entered, at a terrible price. The squad that went inside sent back the Valgsky Report before it was lost. Their names are being read aloud in the ruins of Belarus today."),
    (6, "H06", 798, "Ekibastuz Reclaimed",
     "The hive at Ekibastuz has been destroyed. Its mines once fed the power plants of half of Kazakhstan. Today the steppe is empty, but surveyors say the coal is still there."),
    (7, "H07", 799, "The Surgut Hive Falls",
     "The Surgut Hive in western Siberia has been destroyed. It sat on top of the oil fields that once fuelled the Soviet Union. Engineers have already asked when the first wells can be reopened."),
    (8, "H08", 148, "Lapland Is Free",
     "The Rovaniemi Hive, the northernmost hive in Europe, has been destroyed. For years it threatened Scandinavia from the Arctic Circle. Finnish veterans who were evacuated as children have asked to be among the first allowed home."),
    (9, "H09", 675, "The Anbar Hive Falls",
     "The Anbar Hive in the deserts of Iraq has been destroyed. The land between the Tigris and Euphrates, where the first cities were built, is in human hands again."),
    (10, "H10", 795, "Noginsk Reclaimed",
     "The Noginsk Hive in the Siberian forest has been destroyed. Few people ever lived near it, and the strike force reports nothing but silent taiga in every direction."),
    (11, "H11", 43, "The Danube Is Free",
     "The Budapest Hive, which took the heart of central Europe, has been destroyed. Survivors from Hungary say the bridges over the Danube are gone, but the river still runs where it always did."),
    (12, "H12", 20, "France Breathes Again",
     "The Lyons Hive, which drove France into exile, has been destroyed. In the refugee towns of Quebec people are singing the Marseillaise in the streets. In the ruins of Lyons, soldiers have found a church bell that still rings."),
    (13, "H13", 796, "The Bhopal Hive Falls",
     "The Bhopal Hive in central India has been destroyed. The subcontinent fell to it in a few terrible years, and the Indian Army in exile has fought for this day ever since."),
    (14, "H14", 283, "Dunhuang Reclaimed",
     "The Dunhuang Hive on the old Silk Road has been destroyed. Strike teams report that some of the cliffside caves near the city survived. Nobody yet knows whether the ancient paintings inside did too."),
    (15, "H15", 800, "The Krasnoyarsk Hive Falls",
     "The Krasnoyarsk Hive on the Yenisei has been destroyed. Central Siberia, with its great rivers and dams, is open to humanity once more."),
    (16, "H16", 605, "Chongqing Reclaimed",
     "The Chongqing Hive in Sichuan has been destroyed. The city was China's wartime capital once before. Refugees in Taiwan who were born there are asking when they can go home."),
    (17, "H17", 640, "The Mandalay Hive Falls",
     "The Mandalay Hive in Burma has been destroyed. Its swarms pressed on Southeast Asia for years. COSEAN's front-line towns rang every bell they had when the news arrived."),
    (18, "H18", 330, "Ulan Bator Reclaimed",
     "The Ulan Bator Hive has been destroyed. Mongolia's grasslands are silent and empty. The herders who fled them a generation ago are asking whether the grass will grow back."),
    (19, "H19", 657, "The Amur Is Free",
     "The Blagoveshchensk Hive on the Amur River has been destroyed. Its fall secures the old border between Russia and China and takes the pressure off the Soviet Far East."),
    (20, "H20", 527, "Korea Reclaimed",
     "The Cheorwon Hive, which overran the Korean Peninsula, has been destroyed. Korean refugees in Japan and COSEAN have gathered to watch the news. Many of them left with nothing in 1998 and never expected to see this day."),
    (21, "H21", 789, "Sado Island Reclaimed",
     "The Sadogashima Hive is gone. For three years it sat across the sea from Niigata like a gun pointed at Japan. The island is barely recognisable, but the Sea of Japan is quiet for the first time since 1998."),
    (22, "H22", 792, "Yokohama Reclaimed",
     "The Yokohama Hive has been destroyed. Of all the hives, it was the closest to the heart of Japan, barely forty kilometres from the old capital. Some in Tokyo are asking who will control what is left inside it, and the United Nations has already sent a team to find out."),
    (23, "H23", 574, "The Olyokminsk Hive Falls",
     "The Olyokminsk Hive on the Lena River, built in 1999, has been destroyed. It was one of the youngest hives on Earth, and it never got the chance to grow."),
    (24, "H24", 516, "Khatanga Reclaimed",
     "The Khatanga Hive on the Taymyr Peninsula has been destroyed. It was the northernmost hive in Asia, so far north that the strike force fought part of the battle in the polar night."),
    (25, "H25", 794, "The Verkhoyansk Hive Falls",
     "The Verkhoyansk Hive, in the coldest inhabited place on Earth, has been destroyed. Soviet troops who fought there say the BETA did not mind the cold. The soldiers did."),
    (26, "H26", 797, "Evensk Reclaimed",
     "The Evensk Hive has been destroyed. It was the hive behind the 2001 invasion of Kamchatka and the Super Heavy Laser class. The Kamchatka Line, which held for years, can finally stand down."),
]

# Homecomings: (id, state, city, desc). Fires for a country that holds a core on
# the state and takes it back after BETA held it.
HOMECOMINGS = [
    (301, 531, "Kyoto",
     "Imperial Japanese troops have marched back into Kyoto. The old capital fell on 10 August 1998, and the Imperial court has been in exile in Tokyo ever since. The temples are gone and the streets are unrecognisable. The soldiers raised the flag over the palace grounds anyway."),
    (302, 219, "Moscow",
     "Soviet troops have reached the Kremlin. Moscow was evacuated beyond the Urals when the BETA came, and the government has ruled from Siberia and Alaska ever since. Veterans who left as young conscripts have asked to stand guard on Red Square."),
    (303, 64, "Berlin",
     "Troops have entered Berlin. The city that once stood on the front line between East and West has been a ruin for decades. The soldiers say it is impossible to tell where the Wall once stood. Perhaps that is for the best."),
    (304, 10, "Warsaw",
     "Our troops have marched into Warsaw. The city was rebuilt from ruins once before, after the last war. Its people, scattered across a dozen refugee camps, say they will do it again."),
    (305, 16, "Paris",
     "Our troops have entered Paris. The Eiffel Tower is gone, the boulevards are full of craters and the Seine is choked with debris. In Quebec, the French government in exile has announced it will return home within the year."),
    (306, 202, "Kiev",
     "Soviet troops have retaken Kiev. The golden domes are gone, but the Dnieper still runs past the city. The refugees who fled it are being told that the road home is open."),
]


def esc(s):
    return s.replace('"', '\\"')


def block(lines, indent=2):
    pad = "\t" * indent
    return [pad + ln for ln in lines]


def main():
    ev = ["add_namespace = mvlv_canon", "add_namespace = mvlv_canon_news", "",
          "# Generated by tools/loc/canon_events.py. Edit the tables there, not this file.", ""]
    loc = ["\ufeffl_english:", " # Canon timeline events (tools/loc/canon_events.py)"]

    # Country story events
    for i, trig, pic, title, desc, opts in STORY:
        eid = f"mvlv_canon.{i}"
        ev += ["country_event = {", f"\tid = {eid}", f"\ttitle = {eid}.t", f"\tdesc = {eid}.d",
               f"\tpicture = GFX_mvlv_scene_{pic}", "\tfire_only_once = yes", "\ttrigger = {"]
        ev += block(trig) + ["\t}", "\tmean_time_to_happen = { days = 3 }"]
        loc += [f' {eid}.t:0 "{esc(title)}"', f' {eid}.d:0 "{esc(desc)}"']
        for n, (text, eff) in enumerate(opts):
            key = f"{eid}.{'abc'[n]}"
            ev += ["\toption = {", f"\t\tname = {key}"]
            if len(opts) > 1:
                ev.append(f"\t\tai_chance = {{ factor = {3 if n == 0 else 1} }}")
            if eff:
                ev.append("\t\t" + eff)
            ev.append("\t}")
            loc.append(f' {key}:0 "{esc(text)}"')
        ev += ["}", ""]

    # World news and their watchers
    for i, trig, pic, title, desc, opt, extra in NEWS:
        flag = f"mvlv_canon_news_{i}"
        ev += ["country_event = {", f"\tid = mvlv_canon.{400 + i}", "\thidden = yes",
               "\tfire_only_once = yes", "\ttrigger = {", "\t\tmvlv_canon_watcher = yes",
               f"\t\tNOT = {{ has_global_flag = {flag} }}"]
        ev += block(trig) + ["\t}", "\tmean_time_to_happen = { days = 2 }", "\timmediate = {",
                             f"\t\tset_global_flag = {flag}"]
        ev += block(extra)
        ev += ["\t\tevery_country = {", "\t\t\tlimit = {", f"\t\t\t{NOT_BETA}", "\t\t\t}",
               f"\t\t\tnews_event = {{ id = mvlv_canon_news.{i} days = 1 }}", "\t\t}", "\t}", "}", ""]
        eid = f"mvlv_canon_news.{i}"
        ev += ["news_event = {", f"\tid = {eid}", f"\ttitle = {eid}.t", f"\tdesc = {eid}.d",
               f"\tpicture = GFX_mvlv_news_{pic}", "\tis_triggered_only = yes", "\tmajor = yes",
               "\toption = {", f"\t\tname = {eid}.a", "\t}", "}", ""]
        loc += [f' {eid}.t:0 "{esc(title)}"', f' {eid}.d:0 "{esc(desc)}"', f' {eid}.a:0 "{esc(opt)}"']

    # Hive liberations: watcher 200+n sends 100+n to the liberator and the homeland
    for n, tag, cap, title, desc in HIVES:
        flag = f"mvlv_canon_lib_{tag}"
        ev += [f"# {title}", "country_event = {", f"\tid = mvlv_canon.{200 + n}", "\thidden = yes",
               "\tfire_only_once = yes", "\ttrigger = {", "\t\tmvlv_canon_watcher = yes",
               f"\t\thas_global_flag = mvlv_canon_seen_{tag}", f"\t\tNOT = {{ has_global_flag = {flag} }}",
               f"\t\tOR = {{", f"\t\t\tNOT = {{ country_exists = {tag} }}",
               f"\t\t\t{tag} = {{ has_idea = mvlv_brokenhive }}", "\t\t}", "\t}",
               "\tmean_time_to_happen = { days = 2 }", "\timmediate = {",
               f"\t\tset_global_flag = {flag}", "\t\tset_global_flag = mvlv_canon_any_hive_lost",
               "\t\tevery_country = {", "\t\t\tlimit = {", f"\t\t\t{NOT_BETA}",
               f"\t\t\t\tOR = {{ controls_state = {cap} {cap} = {{ is_core_of = PREV }} }}",
               "\t\t\t}", f"\t\t\tcountry_event = {{ id = mvlv_canon.{100 + n} days = 1 }}", "\t\t}",
               "\t}", "}", ""]
        eid = f"mvlv_canon.{100 + n}"
        ev += ["country_event = {", f"\tid = {eid}", f"\ttitle = {eid}.t", f"\tdesc = {eid}.d",
               "\tpicture = GFX_mvlv_scene_hive_horizon", "\tis_triggered_only = yes", "\toption = {",
               f"\t\tname = {eid}.a",
               f"\t\tif = {{ limit = {{ controls_state = {cap} }} add_war_support = 0.03 army_experience = 10 }}",
               f"\t\tif = {{ limit = {{ {cap} = {{ is_core_of = ROOT }} }} add_timed_idea = {{ idea = mvlv_canon_homecoming days = 180 }} }}",
               "\t\telse = { add_stability = 0.02 }", "\t}", "}", ""]
        loc += [f' {eid}.t:0 "{esc(title)}"', f' {eid}.d:0 "{esc(desc)}"',
                f' {eid}.a:0 "One less hive."']

    # City homecomings
    for i, state, city, desc in HOMECOMINGS:
        eid = f"mvlv_canon.{i}"
        flag = f"mvlv_canon_home_{state}"
        ev += [f"# Homecoming: {city}", "country_event = {", f"\tid = {eid}", f"\ttitle = {eid}.t",
               f"\tdesc = {eid}.d", "\tpicture = GFX_mvlv_scene_ruined_city", "\tfire_only_once = yes",
               "\ttrigger = {", f"\t\thas_global_flag = mvlv_canon_lost_{state}",
               f"\t\tNOT = {{ has_global_flag = {flag} }}", f"\t\tcontrols_state = {state}",
               f"\t\t{state} = {{ is_core_of = ROOT }}", "\t}", "\tmean_time_to_happen = { days = 3 }",
               "\timmediate = {", f"\t\tset_global_flag = {flag}", "\t}", "\toption = {",
               f"\t\tname = {eid}.a", "\t\tadd_timed_idea = { idea = mvlv_canon_homecoming days = 365 }",
               "\t\tadd_political_power = 50", "\t}", "}", ""]
        loc += [f' {eid}.t:0 "Homecoming: {city}"', f' {eid}.d:0 "{esc(desc)}"',
                f' {eid}.a:0 "We are home."']

    # Bookkeeping watcher: remembers which hives existed and which cities the BETA held
    conds = [f"AND = {{ country_exists = {t} NOT = {{ has_global_flag = mvlv_canon_seen_{t} }} }}"
             for _, t, _, _, _ in HIVES]
    conds += [f"AND = {{ NOT = {{ has_global_flag = mvlv_canon_lost_{s} }} {s} = {{ controller = {{ mvlv_is_beta_tag = yes }} }} }}"
              for _, s, _, _ in HOMECOMINGS]
    effs = [f"if = {{ limit = {{ country_exists = {t} }} set_global_flag = mvlv_canon_seen_{t} }}"
            for _, t, _, _, _ in HIVES]
    effs += [f"if = {{ limit = {{ {s} = {{ controller = {{ mvlv_is_beta_tag = yes }} }} }} set_global_flag = mvlv_canon_lost_{s} }}"
             for _, s, _, _ in HOMECOMINGS]
    ev += ["# Bookkeeping: which hives have existed and which cities the BETA have held",
           "country_event = {", "\tid = mvlv_canon.999", "\thidden = yes", "\ttrigger = {",
           "\t\tmvlv_canon_watcher = yes", "\t\tOR = {"] + block(conds, 3) + ["\t\t}", "\t}",
           "\tmean_time_to_happen = { days = 1 }", "\timmediate = {"] + block(effs) + ["\t}", "}", ""]

    with open(os.path.join(ROOT, "events", "MVLV_canon_events.txt"), "w", encoding="utf-8", newline="\n") as f:
        f.write("\n".join(ev))

    # Ideas
    ideas = ["# Generated by tools/loc/canon_events.py", "ideas = {", "\tcountry = {"]
    for key, name, desc, mods in IDEAS:
        ideas += [f"\t\t{key} = {{", "\t\t\tallowed = { always = no }", "\t\t\tpicture = generic_morale_bonus",
                  "\t\t\tmodifier = {"] + block(mods, 4) + ["\t\t\t}", "\t\t}"]
        loc += [f' {key}:0 "{esc(name)}"', f' {key}_desc:0 "{esc(desc)}"']
    ideas += ["\t}", "}", ""]
    with open(os.path.join(ROOT, "common", "ideas", "MVLV_canon_ideas.txt"), "w", encoding="utf-8", newline="\n") as f:
        f.write("\n".join(ideas))

    with open(os.path.join(ROOT, "common", "scripted_triggers", "MVLV_canon_triggers.txt"), "w",
              encoding="utf-8", newline="\n") as f:
        f.write("# Generated by tools/loc/canon_events.py\n"
                "# The one country that sends canon world news, so it is only sent once.\n"
                "mvlv_canon_watcher = {\n\tOR = {\n\t\ttag = UNI\n"
                "\t\tAND = { tag = USA NOT = { country_exists = UNI } }\n"
                "\t\tAND = { tag = JAP NOT = { country_exists = UNI } NOT = { country_exists = USA } }\n"
                "\t}\n}\n")

    with open(os.path.join(ROOT, "localisation", "english", "replace", "MVLV_canon_events_l_english.yml"),
              "w", encoding="utf-8", newline="\n") as f:
        f.write("\n".join(loc) + "\n")
    print(len(STORY), "story,", len(NEWS), "news,", len(HIVES), "hives,", len(HOMECOMINGS), "homecomings,",
          len(IDEAS), "ideas")


if __name__ == "__main__":
    main()
