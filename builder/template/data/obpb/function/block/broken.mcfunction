# Runs once per break, as and at the block marker
# 1. Remove the vanilla drop, then lift older loot that was sinking into the gap
execute align xyz as @e[type=minecraft:item,dx=0,dy=0,dz=0,tag=!obpb.loot,nbt={Age:0s,PickupDelay:10s}] run kill @s
execute align xyz as @e[type=minecraft:item,dx=0,dy=0,dz=0] run tp @s ~0.5 ~1.1 ~0.5
# 2. Count, phase, new block. The block always comes back before any loot is rolled
scoreboard players add @s obpb 1
function obpb:block/phase
function obpb:block/place
# 3. One-time supplies are never skipped
function obpb:block/milestones
# 4. Loot, unless the floor is already covered in items
execute store result score #near obpb if entity @e[type=minecraft:item,distance=..6]
execute if score #near obpb < #item_cap obpb run function obpb:block/payout
execute if score #near obpb >= #item_cap obpb run title @a[distance=..10] actionbar {"text":"Pick up your loot first: drops are paused","color":"red"}
# 5. Stop fresh drops from sliding into the void
execute positioned ~ ~1.1 ~ as @e[type=minecraft:item,distance=..1,tag=!obpb.loot,nbt={PickupDelay:10s}] run data merge entity @s {Motion:[0d,0d,0d],PickupDelay:5s,Tags:["obpb.loot"]}
execute if score #auto_pickup obpb matches 1 positioned ~ ~1.1 ~ as @e[type=minecraft:item,distance=..1,tag=obpb.loot] run tp @s @p[distance=..10,gamemode=!spectator]
