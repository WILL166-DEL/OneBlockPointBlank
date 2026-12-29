# #dm: 0 = counting down, 1 = arena grace period, 2 = fighting, 3 = winner shown
execute as @e[type=minecraft:player,tag=obpb.back] run function obpb:dm/return
# Players who left during an earlier match go home when they rejoin
execute if score #dm obpb matches 0 as @a[tag=obpb.dm] run function obpb:dm/send_back
execute if score #dm obpb matches 0 as @a[tag=obpb.out] run function obpb:dm/send_back
execute if score #dm obpb matches 1.. as @a[tag=obpb.dm] unless score @s obpb.mid = #mid obpb run function obpb:dm/send_back
execute if score #dm obpb matches 1.. as @a[tag=obpb.out] unless score @s obpb.mid = #mid obpb run function obpb:dm/send_back
execute if score #dm obpb matches 1.. run return run function obpb:dm/match
execute if score #dm_on obpb matches 1 if entity @a run function obpb:dm/countdown
