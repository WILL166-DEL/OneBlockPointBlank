scoreboard players set @s obpb.rescue 0
scoreboard players enable @s obpb.rescue
execute unless score #state obpb matches 1 run return fail
execute store result score #now obpb run time query gametime
execute if score @s obpb.cd > #now obpb run return run tellraw @s {"text":"[One Block] Rescue is still recharging.","color":"red"}
scoreboard players operation @s obpb.cd = #now obpb
scoreboard players operation @s obpb.cd += #rescue_cooldown obpb
execute in minecraft:overworld run tp @s 0.5 65 0.5
effect give @s minecraft:resistance 3 4 true
execute in minecraft:overworld if block 0 64 0 #obpb:empty run setblock 0 64 0 minecraft:dirt
loot give @s loot obpb:rescue
