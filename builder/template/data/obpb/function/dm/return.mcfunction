# Runs once the player is alive
tag @s remove obpb.back
tag @s remove obpb.spec
gamemode survival @s
execute if entity @s[tag=obpb.creative] run gamemode creative @s
effect clear @s minecraft:wither
effect clear @s minecraft:glowing
effect give @s minecraft:resistance 5 4 true
effect give @s minecraft:instant_health 1 4 true
execute unless entity @s[tag=obpb.r_ok] in minecraft:overworld run return run tp @s 0.5 65 0.5
data modify storage obpb:dm d set value "minecraft:overworld"
execute if entity @s[tag=obpb.r_nether] run data modify storage obpb:dm d set value "minecraft:the_nether"
execute if entity @s[tag=obpb.r_end] run data modify storage obpb:dm d set value "minecraft:the_end"
execute store result storage obpb:dm x double 0.01 run scoreboard players get @s obpb.rx
execute store result storage obpb:dm y double 0.01 run scoreboard players get @s obpb.ry
execute store result storage obpb:dm z double 0.01 run scoreboard players get @s obpb.rz
function obpb:dm/goto with storage obpb:dm
