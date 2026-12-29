scoreboard players set #dm obpb 2
effect clear @a[tag=obpb.dm] minecraft:resistance
execute in obpb:arena run function obpb:dm/border_close
title @a title {"text":"FIGHT!","color":"red","bold":true}
execute as @a at @s run playsound minecraft:entity.wither.spawn master @s ~ ~ ~ 0.5 1.4
