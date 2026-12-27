execute store result score #blocks obpb if entity @e[type=minecraft:marker,tag=obpb.block]
tellraw @s [{"text":"[One Block] state="},{"score":{"name":"#state","objective":"obpb"}},{"text":" (1 = running), loaded blocks="},{"score":{"name":"#blocks","objective":"obpb"}}]
