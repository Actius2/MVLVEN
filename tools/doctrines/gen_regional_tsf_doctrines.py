# Writes the regional TSF subdoctrines file and a sprite fragment for interface/doctrines/MVLV_doctrines.gfx.
# Usage: python3 gen_regional_tsf_doctrines.py <subdoctrines.txt out> <sprites fragment out>
import sys
UNITS = ["MVLV_tsf_battalion","MVLV_tsf_support_battalion","MVLV_tsa_battalion","MVLV_asa_battalion","MVLV_tsf_specialForces_battalion"]
I = "    "
def terrain(ind, terr):
    """terr: dict terrain -> dict stat->val ; applied to every TSF sub-unit"""
    out=[]
    for u in UNITS:
        out.append(f"{ind}{u} = {{")
        for t,stats in terr.items():
            out.append(f"{ind}{I}{t} = {{")
            for k,v in stats.items(): out.append(f"{ind}{I}{I}{k} = {v}")
            out.append(f"{ind}{I}}}")
        out.append(f"{ind}}}")
    return out
def block(ind, effects):
    out=[]
    for e in effects:
        if isinstance(e,tuple) and e[0]=="TERRAIN":
            out += terrain(ind, e[1]); continue
        k,v=e
        if isinstance(v,dict):
            out.append(f"{ind}{k} = {{")
            for kk,vv in v.items(): out.append(f"{ind}{I}{kk} = {vv}")
            out.append(f"{ind}}}")
        else:
            out.append(f"{ind}{k} = {v}")
    return out

TSF="category_MVLV_tsf_family"; LINE="category_line_tsf_family"; SUP="category_MVLV_tsf_support_family"
HIVE=["hive_gate","hive_gateclass","hive_drift","hive_mainhall","hive_super_mainhall"]
docs = [
# ---------------- United States ----------------
dict(key="us_firepower_supremacy", bloc="MVLV_tsf_bloc_usa", comment="US: firepower over melee", icon="centralized_fire_control",
 base=[(TSF,{"soft_attack":0.08,"hard_attack":0.06,"breakthrough":-0.05})],
 rewards=[
  ("ammunition_abundance",[(TSF,{"soft_attack":0.05})]),
  ("standoff_engagement",[(LINE,{"defense":0.10})]),
  ("phoenix_barrages",[(TSF,{"soft_attack":0.05,"hard_attack":0.05})]),
  ("joint_fire_coordination",[("coordination_bonus",0.05),(SUP,{"soft_attack":0.10,"hard_attack":0.10})]),
  ("doctrine_of_overmatch",[("planning_speed",0.10),(TSF,{"hard_attack":0.05,"defense":0.05})]),
 ]),
dict(key="us_orbital_descent", bloc="MVLV_tsf_bloc_usa", comment="US: Orbital Diver hive drops", icon="infiltration_assault",
 base=[("TERRAIN",{h:{"attack":0.10} for h in HIVE})],
 rewards=[
  ("reentry_shell_drills",[(TSF,{"breakthrough":0.05}),("TERRAIN",{"hive_gate":{"attack":0.10},"hive_gateclass":{"attack":0.10}})]),
  ("orbital_bombardment",[(TSF,{"soft_attack":0.05,"hard_attack":0.05})]),
  ("drop_zone_suppression",[(TSF,{"breakthrough":0.10})]),
  ("main_hall_spearhead",[("TERRAIN",{"hive_mainhall":{"attack":0.20,"defence":0.10},"hive_super_mainhall":{"attack":0.20,"defence":0.10}})]),
  ("diver_veterans",[(TSF,{"max_organisation":5,"default_morale":0.10})]),
 ]),
# ---------------- European Union ----------------
dict(key="eu_blade_armor_combat", bloc="MVLV_tsf_bloc_eu", comment="EU: blade-edged armour close combat", icon="assault_breakthrough",
 base=[(TSF,{"breakthrough":0.05,"hard_attack":0.03})],
 rewards=[
  ("supercarbon_edges",[(TSF,{"breakthrough":0.10})]),
  ("limb_strike_drills",[("TERRAIN",{"urban":{"attack":0.15},"forest":{"attack":0.10},"hills":{"attack":0.10}})]),
  ("close_in_laser_hunting",[("cas_damage_reduction",0.05),(LINE,{"hard_attack":0.05,"air_attack":0.10})]),
  ("rotte_and_schwarm",[(TSF,{"max_organisation":5,"defense":0.05})]),
  ("knights_of_the_continent",[(TSF,{"soft_attack":0.05,"hard_attack":0.05,"breakthrough":0.05})]),
 ]),
dict(key="eu_return_to_continent", bloc="MVLV_tsf_bloc_eu", comment="EU: cross-channel landings to retake Europe", icon="grand_assault",
 base=[(TSF,{"maximum_speed":0.05}),("TERRAIN",{"amphibious":{"attack":0.15}})],
 rewards=[
  ("channel_raids",[("TERRAIN",{"plains":{"attack":0.10},"marsh":{"attack":0.10}})]),
  ("naval_fire_coordination",[(SUP,{"soft_attack":0.10,"hard_attack":0.05})]),
  ("beachhead_drills",[("TERRAIN",{"amphibious":{"attack":0.20},"river":{"attack":0.10}})]),
  ("multinational_squadrons",[("coordination_bonus",0.05),("planning_speed",0.10)]),
  ("homecoming_resolve",[("army_morale_factor",0.10),(TSF,{"defense":0.05})]),
 ]),
# ---------------- Soviet Union ----------------
dict(key="sov_motor_blade_assault", bloc="MVLV_tsf_bloc_sov", comment="Soviet: motor blade melee", icon="schwerpunk",
 base=[(TSF,{"soft_attack":0.04,"hard_attack":0.04,"breakthrough":0.05}),("TERRAIN",{h:{"attack":0.05} for h in HIVE})],
 rewards=[
  ("motor_blade_drills",[(TSF,{"breakthrough":0.10})]),
  ("forearm_blade_charge",[(TSF,{"hard_attack":0.10})]),
  ("terminator_close_in",[(TSF,{"soft_attack":0.05,"defense":0.05})]),
  ("hive_cutting_teams",[("TERRAIN",{h:{"attack":0.15} for h in HIVE})]),
  ("kamchatka_veterans",[(TSF,{"max_organisation":5,"default_morale":0.10})]),
 ]),
dict(key="sov_deep_battle", bloc="MVLV_tsf_bloc_sov", comment="Soviet: echeloned mass waves, accept losses", icon="backhand_blow",
 base=[("land_reinforce_rate",0.02),(TSF,{"breakthrough":0.08,"defense":-0.05})],
 rewards=[
  ("echeloned_waves",[(TSF,{"breakthrough":0.08})]),
  ("second_echelon",[("land_reinforce_rate",0.02),(TSF,{"max_organisation":5})]),
  ("mass_produced_airframes",[(TSF,{"reliability_factor":0.05}),("attrition",-0.05)]),
  ("political_officers",[("army_morale_factor",0.10)]),
  ("unbroken_advance",[(TSF,{"soft_attack":0.05,"hard_attack":0.05,"defense":0.05})]),
 ]),
# ---------------- Third world / frontline states ----------------
dict(key="tw_hand_me_down_fleets", bloc="MVLV_tsf_bloc_third_world", comment="Third world: second-hand TSFs kept flying", icon="dispersed_support",
 base=[("supply_consumption_factor",-0.03),(TSF,{"reliability_factor":0.05})],
 rewards=[
  ("cannibalised_spares",[(TSF,{"reliability_factor":0.05}),("attrition",-0.05)]),
  ("field_refits",[(TSF,{"soft_attack":0.05,"hard_attack":0.05})]),
  ("licence_workshops",[("production_factory_efficiency_gain_factor",0.05)]),
  ("old_birds_old_hands",[(TSF,{"max_organisation":5,"defense":0.05})]),
  ("frugal_logistics",[("supply_consumption_factor",-0.05),(SUP,{"soft_attack":0.05,"hard_attack":0.05})]),
 ]),
dict(key="tw_frontline_survival", bloc="MVLV_tsf_bloc_third_world", comment="Third world: frontline states holding on", icon="delay",
 base=[(TSF,{"defense":0.05}),("TERRAIN",{"desert":{"defence":0.10},"jungle":{"defence":0.10}})],
 rewards=[
  ("desert_and_jungle_warfare",[("TERRAIN",{"desert":{"attack":0.10,"movement":0.10},"jungle":{"attack":0.10,"movement":0.10},"marsh":{"attack":0.05}})]),
  ("refugee_volunteers",[("conscription",0.005),("land_reinforce_rate",0.02)]),
  ("hit_and_fade",[("org_loss_when_moving",-0.10),(TSF,{"maximum_speed":0.05})]),
  ("dig_in_and_endure",[("dig_in_speed_factor",0.20),("max_dig_in",2),(TSF,{"defense":0.05})]),
  ("survival_is_victory",[("army_morale_factor",0.10),(TSF,{"defense":0.05,"breakthrough":0.05})]),
 ]),
]

L=["# Regional TSF subdoctrines: each bloc fights the BETA its own way.",
   "# Generated by tools/doctrines/gen_regional_tsf_doctrines.py, edit the generator and re-run it.",
   "# Who sees which doctrine is decided by the MVLV_tsf_bloc_* triggers in",
   "# common/scripted_triggers/MVLV_tsf_doctrine_triggers.txt",""]
for d in docs:
    k=d["key"]
    L += [f"#{d['comment']}", f"{k} = {{", f"{I}track = tsf", f"{I}name = SUBDOCTRINE_{k.upper()}",
          f"{I}description = SUBDOCTRINE_{k.upper()}_DESC", f"{I}icon = GFX_{k}_medium", "",
          f"{I}xp_cost = 0", f"{I}xp_type = army", "",
          f"{I}visible = {{ {d['bloc']} = yes }}", f"{I}available = {{ {d['bloc']} = yes }}", "",
          f"{I}ai_will_do = {{", f"{I}{I}base = 3", f"{I}}}", "", f"{I}# EFFECTS"]
    L += block(I, d["base"])
    L += ["", f"{I}rewards = {{"]
    for n,(rk,eff) in enumerate(d["rewards"],1):
        L += [f"{I}{I}{rk} = {{", f"{I}{I}#{n}"] + block(I*3, eff) + [f"{I}{I}}}"]
    L += [f"{I}}}", "}", ""]
open(sys.argv[1],"w",encoding="utf-8").write("\n".join(L))
g=["","\t#Regional TSF subdoctrines"]
for d in docs:
    g += ["\tSpriteType = {", f'\t\tname = "GFX_{d["key"]}_medium"', f'\t\ttexturefile = "gfx/interface/doctrines/icons/{d["icon"]}.dds"', "\t\talwaystransparent = yes", "\t}"]
open(sys.argv[2],"w").write("\n".join(g)+"\n")
