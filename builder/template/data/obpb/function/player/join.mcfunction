tag @s add obpb.joined
execute in minecraft:overworld run tp @s 0.5 65 0.5
scoreboard players set @s obpb.cd 0
scoreboard players enable @s obpb.rescue
loot give @s loot obpb:starter
tellraw @s {"text":"[One Block] Break the block for guns and ammo. Stuck? Type /trigger obpb.rescue","color":"gold"}
