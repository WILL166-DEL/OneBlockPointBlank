scoreboard players set #dm obpb 0
execute as @a[tag=obpb.dm] run function obpb:dm/send_back
execute as @a[tag=obpb.out] run function obpb:dm/send_back
execute if score #pvp obpb matches 0 run gamerule pvp false
execute in obpb:arena run forceload remove all
function obpb:dm/reset
execute if score #dm_repeat obpb matches 0 run function obpb:admin/deathmatch_off
