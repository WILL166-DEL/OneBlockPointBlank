# Remember where the player was
tag @s remove obpb.out
tag @s remove obpb.spec
tag @s remove obpb.back
tag @s remove obpb.r_ok
tag @s remove obpb.r_nether
tag @s remove obpb.r_end
tag @s remove obpb.creative
execute if entity @s[nbt={OnGround:1b}] unless dimension obpb:arena run tag @s add obpb.r_ok
execute if dimension minecraft:the_nether run tag @s add obpb.r_nether
execute if dimension minecraft:the_end run tag @s add obpb.r_end
execute store result score @s obpb.rx run data get entity @s Pos[0] 100
execute store result score @s obpb.ry run data get entity @s Pos[1] 100
execute store result score @s obpb.rz run data get entity @s Pos[2] 100
tag @s[gamemode=creative] add obpb.creative
tag @s add obpb.dm
scoreboard players operation @s obpb.mid = #mid obpb
scoreboard players set @s obpb.deaths 0
gamemode survival @s
# Everyone starts healthy. Anyone without a gun gets a sidearm and ammo
effect give @s minecraft:instant_health 1 4 true
effect give @s minecraft:saturation 2 9 true
execute unless items entity @s container.* #obpb:all_guns unless items entity @s weapon.offhand #obpb:all_guns run loot give @s loot obpb:deathmatch_kit
execute in obpb:arena run tp @s 0.5 -58 0.5
