execute if score #state obpb matches 0 if loaded 0 64 0 run function obpb:setup/try
execute if score #state obpb matches 1 as @a[tag=!obpb.joined] run function obpb:player/join
execute as @e[type=minecraft:marker,tag=obpb.block] at @s run function obpb:block/tick
execute as @a[scores={obpb.rescue=1..}] run function obpb:player/rescue
