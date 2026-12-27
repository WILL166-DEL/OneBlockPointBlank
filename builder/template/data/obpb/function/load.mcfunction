# obpb = break count (on each block marker) and #settings
scoreboard objectives add obpb dummy
scoreboard objectives add obpb.phase dummy
scoreboard objectives add obpb.cd dummy
scoreboard objectives add obpb.rescue trigger
function obpb:setup/settings
execute unless score #state obpb matches -1..1 run function obpb:setup/begin
