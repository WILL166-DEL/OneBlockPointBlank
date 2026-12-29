# Ends a running match and restarts the countdown
execute if score #dm obpb matches 1.. run return run function obpb:dm/finish
function obpb:dm/reset
