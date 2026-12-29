scoreboard players set #beat obpb 0
bossbar set obpb:deathmatch players @a
bossbar set obpb:deathmatch color red
execute store result bossbar obpb:deathmatch max run scoreboard players get #dm_size obpb
execute in obpb:arena store result bossbar obpb:deathmatch value run worldborder get
execute if score #dm obpb matches 1 run bossbar set obpb:deathmatch name {"text":"Get ready: no damage yet","color":"green"}
execute if score #dm obpb matches 2 run bossbar set obpb:deathmatch name [{"text":"Fighters left: ","color":"red"},{"score":{"name":"#alive","objective":"obpb"}}]
