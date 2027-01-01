# Next spawn pad, facing the centre
scoreboard players add #pad obpb 1
scoreboard players operation #pad obpb %= #pads obpb
function obpb:dm/pads
