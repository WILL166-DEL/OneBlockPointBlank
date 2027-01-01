scoreboard players add #time obpb 1
execute if score #dm obpb matches 1..2 as @a[tag=obpb.dm,scores={obpb.deaths=1..}] run function obpb:dm/eliminate
execute as @e[type=minecraft:player,tag=obpb.out,tag=!obpb.spec] run function obpb:dm/spectate
# No escaping through portals
execute as @e[type=minecraft:player,tag=obpb.dm] at @s unless dimension obpb:arena in obpb:arena run tp @s 0.5 -58 0.5
execute if score #dm obpb matches 1 run effect give @a[tag=obpb.dm] minecraft:resistance 2 4 true
execute if score #dm obpb matches 1 if score #time obpb >= #dm_grace obpb run function obpb:dm/fight
execute if score #dm obpb matches 2 if score #time obpb = #dm_sudden obpb run function obpb:dm/sudden_death
execute store result score #alive obpb if entity @a[tag=obpb.dm]
execute if score #dm obpb matches 1..2 if score #alive obpb <= #need obpb run function obpb:dm/win
execute if score #dm obpb matches 3 if score #time obpb >= #end_at obpb run return run function obpb:dm/finish
scoreboard players add #beat obpb 1
execute if score #beat obpb matches 20.. run function obpb:dm/match_clock
