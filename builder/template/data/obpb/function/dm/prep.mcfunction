# Loads and rebuilds the arena one 32x32 section at a time, so slower PCs do not freeze
scoreboard players add #prep obpb 1
execute if score #prep obpb matches 1 in obpb:arena run forceload add -80 -80 79 -49
execute if score #prep obpb matches 5 in obpb:arena run forceload add -80 -48 79 -17
execute if score #prep obpb matches 9 in obpb:arena run forceload add -80 -16 79 15
execute if score #prep obpb matches 13 in obpb:arena run forceload add -80 16 79 47
execute if score #prep obpb matches 17 in obpb:arena run forceload add -80 48 79 79
execute if score #prep obpb matches 24 run scoreboard players set #arena obpb 0
execute if score #prep obpb matches 24 in obpb:arena if loaded 0 -60 0 run scoreboard players set #arena obpb 1
execute if score #prep obpb matches 24 unless score #arena obpb matches 1 run return run function obpb:dm/no_arena
execute if score #prep obpb matches 30 in obpb:arena run place template obpb:arena/t0 -80 -63 -80
execute if score #prep obpb matches 34 in obpb:arena run place template obpb:arena/t1 -80 -63 -48
execute if score #prep obpb matches 38 in obpb:arena run place template obpb:arena/t2 -80 -63 -16
execute if score #prep obpb matches 42 in obpb:arena run place template obpb:arena/t3 -80 -63 16
execute if score #prep obpb matches 46 in obpb:arena run place template obpb:arena/t4 -80 -63 48
execute if score #prep obpb matches 50 in obpb:arena run place template obpb:arena/t5 -48 -63 -80
execute if score #prep obpb matches 54 in obpb:arena run place template obpb:arena/t6 -48 -63 -48
execute if score #prep obpb matches 58 in obpb:arena run place template obpb:arena/t7 -48 -63 -16
execute if score #prep obpb matches 62 in obpb:arena run place template obpb:arena/t8 -48 -63 16
execute if score #prep obpb matches 66 in obpb:arena run place template obpb:arena/t9 -48 -63 48
execute if score #prep obpb matches 70 in obpb:arena run place template obpb:arena/t10 -16 -63 -80
execute if score #prep obpb matches 74 in obpb:arena run place template obpb:arena/t11 -16 -63 -48
execute if score #prep obpb matches 78 in obpb:arena run place template obpb:arena/t12 -16 -63 -16
execute if score #prep obpb matches 82 in obpb:arena run place template obpb:arena/t13 -16 -63 16
execute if score #prep obpb matches 86 in obpb:arena run place template obpb:arena/t14 -16 -63 48
execute if score #prep obpb matches 90 in obpb:arena run place template obpb:arena/t15 16 -63 -80
execute if score #prep obpb matches 94 in obpb:arena run place template obpb:arena/t16 16 -63 -48
execute if score #prep obpb matches 98 in obpb:arena run place template obpb:arena/t17 16 -63 -16
execute if score #prep obpb matches 102 in obpb:arena run place template obpb:arena/t18 16 -63 16
execute if score #prep obpb matches 106 in obpb:arena run place template obpb:arena/t19 16 -63 48
execute if score #prep obpb matches 110 in obpb:arena run place template obpb:arena/t20 48 -63 -80
execute if score #prep obpb matches 114 in obpb:arena run place template obpb:arena/t21 48 -63 -48
execute if score #prep obpb matches 118 in obpb:arena run place template obpb:arena/t22 48 -63 -16
execute if score #prep obpb matches 122 in obpb:arena run place template obpb:arena/t23 48 -63 16
execute if score #prep obpb matches 126 in obpb:arena run place template obpb:arena/t24 48 -63 48
execute if score #prep obpb matches 135 in obpb:arena positioned 0 -60 0 run kill @e[type=minecraft:item,distance=0..]
execute if score #prep obpb matches 135 in obpb:arena run function obpb:dm/border_open
execute if score #prep obpb matches 135 run scoreboard players set #prep obpb 1000
