# Never touch a normal world: only a void world has no bedrock at the bottom
execute if block 0 -64 0 minecraft:bedrock run return run function obpb:setup/disable
execute unless block 0 64 0 #obpb:empty run return run function obpb:setup/disable
scoreboard players set #state obpb 1
gamerule keep_inventory true
gamerule respawn_radius 0
setworldspawn 0 65 0
execute positioned 0 64 0 run function obpb:admin/new_block
forceload remove 0 0
