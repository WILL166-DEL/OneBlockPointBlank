# obpb = break count (on each block marker) and #settings
scoreboard objectives add obpb dummy
scoreboard objectives add obpb.phase dummy
scoreboard objectives add obpb.cd dummy
scoreboard objectives add obpb.rescue trigger
# Deathmatch: match number, deaths, and where to send each player back to
scoreboard objectives add obpb.mid dummy
scoreboard objectives add obpb.deaths deathCount
scoreboard objectives add obpb.rx dummy
scoreboard objectives add obpb.ry dummy
scoreboard objectives add obpb.rz dummy
bossbar add obpb:deathmatch {"text":"Deathmatch"}
scoreboard players set #20 obpb 20
scoreboard players set #60 obpb 60
function obpb:setup/settings
execute unless score #state obpb matches -1..1 run function obpb:setup/begin
