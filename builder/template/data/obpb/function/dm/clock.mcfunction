scoreboard players set #beat obpb 0
scoreboard players operation #sec obpb = #dm_left obpb
scoreboard players operation #sec obpb /= #20 obpb
execute if score #sec obpb matches ..-1 run scoreboard players set #sec obpb 0
scoreboard players operation #m obpb = #sec obpb
scoreboard players operation #m obpb /= #60 obpb
scoreboard players operation #s obpb = #sec obpb
scoreboard players operation #s obpb %= #60 obpb
bossbar set obpb:deathmatch players @a
bossbar set obpb:deathmatch color yellow
execute store result bossbar obpb:deathmatch max run scoreboard players get #dm_secs obpb
execute store result bossbar obpb:deathmatch value run scoreboard players get #sec obpb
execute if score #hold obpb matches 1 run return run bossbar set obpb:deathmatch name {"text":"Deathmatch: waiting for more players","color":"yellow"}
execute if score #s obpb matches 10.. run bossbar set obpb:deathmatch name [{"text":"Deathmatch in ","color":"yellow"},{"score":{"name":"#m","objective":"obpb"}},{"text":":"},{"score":{"name":"#s","objective":"obpb"}}]
execute if score #s obpb matches ..9 run bossbar set obpb:deathmatch name [{"text":"Deathmatch in ","color":"yellow"},{"score":{"name":"#m","objective":"obpb"}},{"text":":0"},{"score":{"name":"#s","objective":"obpb"}}]
execute if score #sec obpb matches 300 run tellraw @a {"text":"[Deathmatch] 5 minutes left. Get your guns and ammo ready!","color":"gold"}
execute if score #sec obpb matches 60 run tellraw @a {"text":"[Deathmatch] 1 minute left!","color":"red"}
execute if score #sec obpb matches 1..10 run title @a title {"score":{"name":"#sec","objective":"obpb"},"color":"red"}
execute if score #sec obpb matches 1..10 as @a at @s run playsound minecraft:block.note_block.hat master @s
