scoreboard players set #dm obpb 1
scoreboard players set #time obpb 0
scoreboard players set #beat obpb 0
scoreboard players set #force obpb 0
scoreboard players add #mid obpb 1
execute store result score #pvp obpb run gamerule pvp
gamerule pvp true
tag @a remove obpb.dm
execute as @e[type=minecraft:player,gamemode=!spectator] at @s run function obpb:dm/enter
function obpb:dm/spread
execute store result score #alive obpb if entity @a[tag=obpb.dm]
# With two or more fighters the last one standing wins; a solo test runs until that player dies
scoreboard players set #need obpb 1
execute if score #alive obpb matches ..1 run scoreboard players set #need obpb 0
title @a title {"text":"DEATHMATCH","color":"red","bold":true}
title @a subtitle {"text":"Last one standing wins. The border is closing!"}
execute as @a at @s run playsound minecraft:entity.ender_dragon.growl master @s ~ ~ ~ 0.6
