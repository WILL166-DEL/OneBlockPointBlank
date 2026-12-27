# Stops the nearest One Block regenerating
execute as @e[type=minecraft:marker,tag=obpb.block,distance=..5,limit=1,sort=nearest] run kill @s
