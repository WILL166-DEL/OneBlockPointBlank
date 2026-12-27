execute if block ~ ~ ~ #obpb:empty run function obpb:block/broken
# Lift anyone who dropped into the gap before the new block arrived
execute align xyz as @a[dx=0,dy=0,dz=0,gamemode=!spectator] at @s align y run tp @s ~ ~1 ~
