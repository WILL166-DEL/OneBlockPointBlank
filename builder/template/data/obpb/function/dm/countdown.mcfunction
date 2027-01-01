# Only runs while someone is online, so it measures time actually played
execute store result score #n obpb if entity @a[gamemode=!spectator]
scoreboard players set #hold obpb 0
execute if score #dm_left obpb matches ..200 if score #n obpb < #dm_min obpb unless score #force obpb matches 1 run scoreboard players set #hold obpb 1
execute if score #hold obpb matches 0 run scoreboard players remove #dm_left obpb 1
execute if score #dm_left obpb matches ..600 unless score #prep obpb matches 1000.. run function obpb:dm/prep
scoreboard players add #beat obpb 1
execute if score #beat obpb matches 20.. run function obpb:dm/clock
execute if score #hold obpb matches 0 if score #dm_left obpb matches ..0 if score #prep obpb matches 1000.. run function obpb:dm/start
