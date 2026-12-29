scoreboard players set #dm obpb 3
scoreboard players operation #end_at obpb = #time obpb
scoreboard players add #end_at obpb 200
execute in obpb:arena run function obpb:dm/border_open
effect clear @a[tag=obpb.dm] minecraft:wither
effect give @a[tag=obpb.dm] minecraft:resistance 15 4 true
bossbar set obpb:deathmatch name {"text":"Deathmatch over","color":"gold"}
title @a subtitle {"text":"Deathmatch over"}
execute if score #alive obpb matches 0 run return run title @a title {"text":"Nobody survived","color":"gray"}
title @a title [{"selector":"@a[tag=obpb.dm]","color":"gold"},{"text":" wins!","color":"gold"}]
tellraw @a [{"text":"[Deathmatch] Winner: ","color":"gold"},{"selector":"@a[tag=obpb.dm]"}]
execute as @a at @s run playsound minecraft:ui.toast.challenge_complete master @s
