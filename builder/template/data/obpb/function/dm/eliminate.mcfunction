tag @s remove obpb.dm
tag @s add obpb.out
scoreboard players set @s obpb.deaths 0
tellraw @a [{"selector":"@s","color":"red"},{"text":" is out of the deathmatch!","color":"gray"}]
execute as @a at @s run playsound minecraft:entity.lightning_bolt.thunder master @s ~ ~ ~ 0.4
