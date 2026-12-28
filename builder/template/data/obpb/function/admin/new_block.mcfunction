# Adds another One Block where you stand (its own counter and phase)
execute align xyz if entity @e[type=minecraft:marker,tag=obpb.block,dx=0,dy=0,dz=0] run return fail
execute align xyz positioned ~0.5 ~ ~0.5 run summon minecraft:marker ~ ~ ~ {Tags:["obpb.block","obpb.new"]}
setblock ~ ~ ~ minecraft:grass_block
execute as @e[type=minecraft:marker,tag=obpb.new] at @s run function obpb:admin/init_block
