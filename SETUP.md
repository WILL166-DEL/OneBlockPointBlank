# One Block: Point Blank (Fabric 26.1.2)

## Folder tree

```
<your instance>/                     (.minecraft, or the instance folder in Prism, Modrinth or CurseForge)
├─ mods/
│  ├─ fabric-api-....jar
│  ├─ geckolib-fabric-26.1.2-5.5.2.jar
│  ├─ pointblank-fabric-26.1.2-2.2.0.jar
│  └─ oneblock-point-blank.jar   the One Block and all its loot tables
├─ pointblank/                         content pack .zip files go here, not in mods/
├─ config/                             made by the mods; nothing to add
├─ builder/
│  ├─ settings.json                    phases, chances, block faces, survival drops
│  ├─ arsenal.json                     gun -> tier and ammo
│  ├─ Build-OneBlockPointBlank.ps1
│  └─ template/                        the One Block engine (datapack functions)
└─ Build Pools.bat                     rebuilds the jar after any change
```

There is no kubejs/ folder, and no datapacks/ folder to manage. The jar carries the datapack, so it loads in every world.

## Build it

1. Make a Fabric 26.1.2 instance. Set memory to 4 GB (3 GB if the PC has 8 GB and other programs open).
2. Copy everything from this zip into the instance folder.
3. Add the mods listed in `mods/MODS-TO-ADD.txt`.
4. Put any content packs in `pointblank/`, still zipped.
5. Close Minecraft and double-click `Build Pools.bat`. Read the last lines it prints.
6. Start the game. Create a new world: More > World Type > **One Block: Point Blank**. Turn commands on for testing.
7. Press Alt + Y, open Configuration, and turn **Destroy Blocks** off, or grenades will destroy your island.

## Check it works

Run these in a throwaway world.

| Do this | You should see |
|---|---|
| Join the world | You stand on one grass block with wooden tools and bread |
| `/function obpb:admin/status` | state=1, loaded blocks=1 |
| Break the block 10 times | It returns each time; oak logs, dirt, a sapling, cobblestone and a water bucket all arrive |
| `/function obpb:test/all_guns` | One of every gun. Compare with the count the builder printed |
| `/function obpb:test/all_ammo` | One of every ammo type |
| `/function obpb:test/phase_1` to `phase_5` | 20 sample drops. Every gun comes with ammo |
| Load and fire one gun from each calibre | It reloads. If not, fix its ammo in `arsenal.json` and rebuild |
| Stand next to the block, `/function obpb:admin/set_phase_5`, break it | Endgame drops |
| `/trigger obpb.rescue` | You return to the block with dirt, a sapling and bread |
| Quit, reopen the world | The count and phase are kept |

## Deathmatch

After 30 minutes of play, everyone is teleported to a stadium with four districts around a raised centre: a foundry, a neon city, a frozen fortress and a jungle temple. Coloured beams mark the middle. The border closes in for 5 minutes, and the last one standing wins.

- A bar at the top counts down. The clock only runs while someone is online, and is saved when you quit.
- It needs 2 players. With one, it waits at 10 seconds until someone joins.
- You bring your own gear and keep it if you die. Anyone without a gun gets a pistol and ammo.
- Nobody can be hurt for the first 15 seconds. Outside the border, you take damage.
- If you die, you watch as a spectator. When it ends, everyone goes back to where they were and the 30 minutes start again.
- If nobody has won 1 minute after the border stops, sudden death begins.
- The arena is its own dimension, rebuilt before every match. Your island and its border are never touched.

| Command | What it does |
|---|---|
| `/function obpb:admin/deathmatch_start` | Starts a match in 10 seconds, even alone |
| `/function obpb:admin/deathmatch_stop` | Ends the match, sends everyone back and restarts the clock |
| `/function obpb:admin/deathmatch_off` and `deathmatch_on` | Turns deathmatches off or on |

Change the time, border speed and sizes under `deathmatch` in `builder/settings.json`. `arenaSize` can be 64 to 96. The arena itself is drawn by `tools/make_arena.py` in the GitHub repo.

**Updating from an older version:** back up your world, replace `oneblock-point-blank.jar`, and open the same world.

## Multiplayer and LAN

- Server and every player need the same Minecraft version, Point Blank version and content pack zips.
- Build once, then give everyone the same `mods/` and `pointblank/` folders.
- On a dedicated server, use the lines in `server/server.properties.txt` before the first start.
- The island is shared. For a second island, stand in the empty spot where its block should go and run `/function obpb:admin/new_block`. It has its own count and phase.
- On a server, only an operator can change Destroy Blocks.

## Change things

Edit, run `Build Pools.bat`, restart the game.

- **More guns:** raise `gun` in a phase's `weights` in `settings.json`.
- **Faster progression:** lower `breaks`.
- **A content pack gun in an earlier phase:** add it to `guns` in `arsenal.json`, such as `"doom_plasmagun": [3, "doom_cell"]`.
- **Loot straight to your inventory:** `/function obpb:admin/auto_pickup_on`.

## Fix problems

| Problem | Cause and fix |
|---|---|
| World type is not in the list | Fabric API is missing, or the jar is not in `mods/` |
| "This is not a One Block world" | The world was made with another type. Make a new one |
| Survival drops work but no guns | Point Blank is not loaded, or its item names changed. Run `Build Pools.bat` with its jar in `mods/` |
| Some breaks drop nothing | A content pack was removed. Rebuild |
| "Pick up your loot first" | 40 item stacks are lying nearby. Collect them, or raise `itemCap` |
| Block does not come back | Run `/function obpb:admin/status`. If loaded blocks is 0, stand in the block's spot and run `obpb:admin/new_block` |
| Block flickers, or drops come twice | Another One Block mod or datapack is installed. Remove it |
| "The arena is missing" | Close and reopen the world, then run `/function obpb:admin/deathmatch_on` |
| Kicked on join, or a registry mismatch | Different content packs or versions. Copy the server's `mods/` and `pointblank/` |
| Content pack crashes on start | Remove packs, then add them back one at a time. Check `logs/latest.log` |
| Content pack not found | `ext.json` must be at the top of the zip, not inside another folder |
| Lag when shooting | Particles: Minimal, view distance 6, simulation distance 5, and drop tracers-heavy packs |
