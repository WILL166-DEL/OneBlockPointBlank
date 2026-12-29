# Loads and rebuilds the arena a piece per tick, so slower PCs do not freeze
scoreboard players add #prep obpb 1
execute if score #prep obpb matches 1 in obpb:arena run forceload add -56 -56 -1 -1
execute if score #prep obpb matches 5 in obpb:arena run forceload add 0 -56 55 -1
execute if score #prep obpb matches 9 in obpb:arena run forceload add -56 0 -1 55
execute if score #prep obpb matches 13 in obpb:arena run forceload add 0 0 55 55
execute if score #prep obpb matches 20 run scoreboard players set #arena obpb 0
execute if score #prep obpb matches 20 in obpb:arena if loaded 0 -60 0 run scoreboard players set #arena obpb 1
execute if score #prep obpb matches 20 unless score #arena obpb matches 1 run return run function obpb:dm/no_arena
execute if score #prep obpb matches 21 in obpb:arena run fill -48 -63 -48 47 -61 47 minecraft:stone_bricks
execute if score #prep obpb matches 23 in obpb:arena run fill -48 -60 -48 47 -58 47 minecraft:air
execute if score #prep obpb matches 25 in obpb:arena run fill -48 -57 -48 47 -55 47 minecraft:air
execute if score #prep obpb matches 27 in obpb:arena run fill -48 -54 -48 47 -52 47 minecraft:air
execute if score #prep obpb matches 29 in obpb:arena run fill -48 -51 -48 47 -49 47 minecraft:air
execute if score #prep obpb matches 31 in obpb:arena run fill -48 -48 -48 47 -46 47 minecraft:air
execute if score #prep obpb matches 35 in obpb:arena run function obpb:dm/build
execute if score #prep obpb matches 40 in obpb:arena positioned 0 -60 0 run kill @e[type=minecraft:item,distance=0..]
execute if score #prep obpb matches 40 in obpb:arena run function obpb:dm/border_open
execute if score #prep obpb matches 40 run scoreboard players set #prep obpb 100
