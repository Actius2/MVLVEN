-- MVLVEN game rules that were tuned for the BETA war.
--
-- The original release shipped a full copy of the base game defines with these
-- values edited. That copy was removed because it was out of date for the
-- current game version, which silently reset all of them to the base game.
-- Only the edited values are restored here, so new base-game defines stay intact.
-- Supply, attrition, AI front planning and fort handling are what keep the hives
-- able to field and sustain their huge armies.

-- NCountry
NDefines.NCountry.RESISTANCE_STRENGTH_FROM_NEIGHBORS = 0                    -- base game 0.5
NDefines.NCountry.REINFORCEMENT_DELIVERY_SPEED_MIN = 1                      -- base game 0.6
NDefines.NCountry.MIN_NAVAL_SUPPLY_EFFICIENCY = 1                           -- base game 0.1
NDefines.NCountry.INVASION_REPORT_EXPERATION_DAYS = 15                      -- base game 30.0
NDefines.NCountry.SPECIAL_FORCES_CAP_MIN = 80                               -- base game 24.0

-- NProduction
NDefines.NProduction.BASE_FACTORY_SPEED = 4                                 -- base game 5.0
NDefines.NProduction.BASE_FACTORY_SPEED_MIL = 3.5                           -- base game 4.5
NDefines.NProduction.BASE_FACTORY_SPEED_NAV = 2.0                           -- base game 2.5
NDefines.NProduction.ANNEX_CONVOYS_RATIO = 0                                -- base game 0.15
NDefines.NProduction.EQUIPMENT_MODULE_ADD_XP_COST = 1.0                     -- base game 5.0
NDefines.NProduction.EQUIPMENT_MODULE_REPLACE_XP_COST = 1.0                 -- base game 6.0
NDefines.NProduction.EQUIPMENT_MODULE_CONVERT_XP_COST = 1.0                 -- base game 3.0

-- NMilitary
NDefines.NMilitary.HOURLY_ORG_MOVEMENT_IMPACT = -0.1                        -- base game -0.2
NDefines.NMilitary.BASE_DIVISION_BRIGADE_GROUP_COST = 1                     -- base game 20.0
NDefines.NMilitary.BASE_DIVISION_SUPPORT_SLOT_COST = 1                      -- base game 10.0
NDefines.NMilitary.ATTRITION_EQUIPMENT_LOSS_CHANCE = 0.005                  -- base game 0.1
NDefines.NMilitary.ATTRITION_WHILE_MOVING_FACTOR = 1.2                      -- base game 1.0
NDefines.NMilitary.CONSTANT_XP_RATIO_FOR_MULTIPLE_LEADERS_IN_SAME_COMBAT = 1 -- base game 0.5
NDefines.NMilitary.ENEMY_AIR_SUPERIORITY_DEFENSE = 0.75                     -- base game 0.7
NDefines.NMilitary.ENEMY_AIR_SUPERIORITY_DEFENSE_STEEPNESS = 625            -- base game 112.0
NDefines.NMilitary.MIN_VP_NEEDED_FOR_DEFENSE_ORDER_ASSIGNMENTS = 50         -- base game 1.0
NDefines.NMilitary.PLAN_PROVINCE_LOW_VP_IMPORTANCE_FRONT = 0                -- base game 2.0
NDefines.NMilitary.PLAN_PROVINCE_HIGH_VP_IMPORTANCE_FRONT = 0               -- base game 2.75
NDefines.NMilitary.PLAN_PORVINCE_PORT_BASE_IMPORTANCE = 0                   -- base game 12.0
NDefines.NMilitary.PLAN_PORVINCE_PORT_LEVEL_FACTOR = 0                      -- base game 1.5
NDefines.NMilitary.PLAN_PORVINCE_AIRFIELD_BASE_IMPORTANCE = 0               -- base game 3.0
NDefines.NMilitary.PLAN_PORVINCE_AIRFIELD_POPULATED_FACTOR = 0              -- base game 1.5
NDefines.NMilitary.PLAN_PORVINCE_AIRFIELD_LEVEL_FACTOR = 0                  -- base game 0.25
NDefines.NMilitary.PLAN_PORVINCE_RESISTANCE_BASE_IMPORTANCE = 0.0           -- base game 10.0
NDefines.NMilitary.PLAN_PROVINCE_VP_PORT_FACTOR = 0                         -- base game 0.25
NDefines.NMilitary.PLAN_AREA_DEFENSE_COAST_NO_FORT_IMPORTANCE = 0           -- base game 1.1
NDefines.NMilitary.PLAN_PROVINCE_PRIO_DISTRIBUTION_MIN = 0.3                -- base game 0.7
NDefines.NMilitary.NUKE_DELAY_HOURS = 2                                     -- base game 12.0
NDefines.NMilitary.BASE_CAPTURE_EQUIPMENT_RATIO = 0.1                       -- base game 0.0
NDefines.NMilitary.HOURS_REQ_REJOIN_BORDER_WAR_FOR_INJURED_UNITS = -1       -- base game 336.0

-- NNavy
NDefines.NNavy.COMBAT_MIN_HIT_CHANCE = 0.02                                 -- base game 0.05
NDefines.NNavy.AMPHIBIOUS_INVADE_SPEED_BASE = 1.0                           -- base game 0.5
NDefines.NNavy.OUT_OF_FUEL_RANGE_FACTOR = 0                                 -- base game -0
NDefines.NNavy.AGGRESION_MULTIPLIER_FOR_COMBAT = 1.0                        -- base game 1.2
NDefines.NNavy.MIN_SHIP_COUNT_FOR_TASK_FORCE_ROLE_ASSIGNMENT = 2            -- base game 4.0

-- NRailwayGun
NDefines.NRailwayGun.BASE_CAPTURE_CHANCE = 0.0                              -- base game 0.2

-- NAI
NDefines.NAI.PRODUCTION_EQUIPMENT_SURPLUS_FACTOR_GARRISON = 0               -- base game 0.3
NDefines.NAI.FORT_LEVEL_TO_CONSIDER_HIGHLY_FORTIFIED = 10                   -- base game 1.0
NDefines.NAI.PLAN_VALUE_FORTIFICATION_LEVEL_MAX_PENALTY = 0                 -- base game -0.5
NDefines.NAI.FORTIFIED_RATIO_TO_CONSIDER_A_FRONT_FORTIFIED = 1              -- base game 0.5
NDefines.NAI.HEAVILY_FORTIFIED_RATIO_TO_CONSIDER_A_FRONT_FORTIFIED = 1      -- base game 0.5
NDefines.NAI.AREA_DEFENSE_IMPORTANCE_FACTOR = 0.0                           -- base game 1.0
NDefines.NAI.STATE_CONTROL_FOR_AREA_DEFENSE = 0                             -- base game 0.4
NDefines.NAI.LAND_COMBAT_ENEMY_COASTAL_FORTS_AIR_IMPORTANCE = 0             -- base game 3.0
NDefines.NAI.ASSIGN_DEFENSE_ARMY_ENTRENCHMENT_FACTOR = 0                    -- base game 2.0
NDefines.NAI.ENEMY_FORTIFICATION_FACTOR_FOR_FRONT_REQUESTS = 1.0            -- base game 2.0
NDefines.NAI.MANPOWER_RATIO_REQUIRED_TO_PRIO_MOBILIZATION_LAW = 0.55        -- base game 0.4
NDefines.NAI.NAVAL_BASE_RATIO_ALLOCATED_FOR_REPAIRS = 0.5                   -- base game 0.25
NDefines.NAI.NAVAL_BASE_RATIO_ALLOCATED_FOR_REPAIRS_IN_WAR_TIME = 0.75      -- base game 0.6
NDefines.NAI.MAX_FUEL_CONSUMPTION_RATIO_FOR_AIR_TRAINING = 1.0              -- base game 0.2
NDefines.NAI.MIN_INVASION_PLAN_VALUE_TO_EXECUTE = 0.3                       -- base game 0.2
NDefines.NAI.MIN_INVASION_ORG_FACTOR_TO_EXECUTE = 0.4                       -- base game 0.75
NDefines.NAI.AREA_DEFENSE_SETTING_PORTS = false                             -- base game true
NDefines.NAI.AREA_DEFENSE_SETTING_FORTS = true                              -- base game false
NDefines.NAI.AREA_DEFENSE_SETTING_COASTLINES = false                        -- base game true

-- NSupply
NDefines.NSupply.MAX_RAILWAY_LEVEL = 6                                      -- base game 5.0
NDefines.NSupply.INFRA_TO_SUPPLY = 10                                       -- base game 0.3
NDefines.NSupply.AI_FRONT_MINIMUM_UNITS_PER_PROVINCE_FOR_SUPPLY_CALCULATIONS = 100 -- base game 1.0
NDefines.NSupply.SUPPLY_THRESHOLD_FOR_ARMY_ATTRITION = 0.01                 -- base game 0.35
