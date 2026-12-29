# Starts the match in 10 seconds, even with one player
execute if score #dm obpb matches 1.. run return fail
scoreboard players set #dm_on obpb 1
scoreboard players set #force obpb 1
scoreboard players set #dm_left obpb 200
