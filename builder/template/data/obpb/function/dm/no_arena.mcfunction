scoreboard players set #dm_on obpb 0
scoreboard players set #prep obpb 0
bossbar set obpb:deathmatch players
tellraw @a {"text":"[Deathmatch] The arena is missing, so deathmatch is off. Restart the world to load it, then run /function obpb:admin/deathmatch_on","color":"red"}
