# One Block: Point Blank

A Minecraft mod where you start on a single block. Each time you break it, it comes back and drops guns, matching ammo, attachments and gear. After 30 minutes, every player is teleported into a deathmatch arena with a border that keeps closing in.

**[Download the latest version](https://github.com/WILL166-DEL/OneBlockPointBlank/releases/latest)** | Minecraft **26.1.2** | **Fabric**

![The deathmatch arena](docs/arena.jpg)
*Preview of the deathmatch arena, drawn from the real build with Minecraft's textures.*

## Mods you need

This mod does not work on its own. Put all four files in your `mods` folder:

| Mod | Why you need it |
|---|---|
| `oneblock-point-blank.jar` ([download](https://github.com/WILL166-DEL/OneBlockPointBlank/releases/latest)) | The One Block, the drops and the deathmatch |
| [Fabric API](https://modrinth.com/mod/fabric-api) | The mod won't start without it |
| [Vic's Point Blank](https://modrinth.com/mod/vics-point-blank) | Adds the guns. Without it you only get ordinary items |
| [GeckoLib](https://modrinth.com/mod/geckolib) | Point Blank needs it |

Always choose the **Fabric** file for **26.1.2**. Everyone who joins your world needs the same four files.

**Optional:** Sodium, Lithium and FerriteCore help on slower PCs.

**Don't add:** another One Block mod or datapack. Two would fight over the same block.

## Install

1. In your launcher, install and select **Fabric 26.1.2**.
2. Put the four files in the `mods` folder.
3. Start Minecraft and create a new world.
4. Set **World Type** to **One Block: Point Blank**, and turn **Allow Commands** on.
5. In the world, press **Alt + Y**, open Configuration and turn off **Destroy Blocks**, so explosions don't wreck your island.

## How to test it

Use a new world that you don't mind losing. Press **T**, paste a command and press Enter.

### 1. The One Block

1. Run `/function obpb:admin/status`. It should say `state=1` and `loaded blocks=1`.
2. Break the block 10 times. It should come back every time, and you shouldn't fall.
3. By then you should have been given logs, dirt, saplings, cobblestone and a water bucket.

### 2. The guns

1. Run `/function obpb:test/all_guns`. You should get one of every gun: 61 in total. Extras land at your feet.
2. Run `/function obpb:test/all_ammo`.
3. Load and fire a few different guns. Check that each one reloads with its own ammo.
4. Run `/clear` to empty your inventory. **This deletes everything you are carrying.**

### 3. The phases

Better guns unlock as you break more blocks:

| Phase | Starts at | Jump there |
|---|---|---|
| 1. Sidearms | 0 blocks | `/function obpb:admin/set_phase_1` |
| 2. Close Quarters | 150 | `/function obpb:admin/set_phase_2` |
| 3. Assault | 400 | `/function obpb:admin/set_phase_3` |
| 4. Heavy Weapons | 800 | `/function obpb:admin/set_phase_4` |
| 5. Black Budget | 1,400 | `/function obpb:admin/set_phase_5` |

Stand next to the block, run one, then break the block a few times. Every gun should drop with ammo.

### 4. The deathmatch

1. Run `/function obpb:admin/deathmatch_start`. It starts in 10 seconds, even if you are alone.
2. You should land on a spawn pad in the stadium, facing the centre. Nobody can be hurt for the first 15 seconds.
3. Look around: there is a foundry, a neon city, a frozen fortress and a jungle temple, with a raised centre marked by four coloured beams.
4. The border should then start closing in. Standing outside it should hurt you.
5. Run `/function obpb:admin/deathmatch_stop`. You should go back to where you were.

Then play a full match with at least one friend. The last player standing should win, and anyone who dies should watch as a spectator until it ends.

## All the commands

Commands need **Allow Commands** on, or operator rights on a server. Only `/trigger obpb.rescue` works for everyone.

| Command | What it does |
|---|---|
| `/trigger obpb.rescue` | Brings you back to the block with a few supplies. Works once every 5 minutes, and not during a deathmatch |
| `/function obpb:admin/status` | Shows whether the One Block is running |
| `/function obpb:admin/set_phase_1` (up to `5`) | Jumps the nearest One Block to that phase |
| `/function obpb:admin/deathmatch_start` | Starts a deathmatch in 10 seconds |
| `/function obpb:admin/deathmatch_stop` | Ends the match and restarts the 30 minute clock |
| `/function obpb:admin/deathmatch_off` | Turns deathmatches off |
| `/function obpb:admin/deathmatch_on` | Turns deathmatches back on |
| `/function obpb:admin/auto_pickup_on` | Sends drops straight to the nearest player |
| `/function obpb:admin/auto_pickup_off` | Drops land on the block again |
| `/function obpb:admin/new_block` | Adds another One Block where you are standing |
| `/function obpb:admin/remove_block` | Stops the nearest One Block coming back |
| `/function obpb:test/all_guns` | Gives you every gun |
| `/function obpb:test/all_ammo` | Gives you every ammo type |
| `/function obpb:test/all_attachments` | Gives you every attachment |
| `/function obpb:test/phase_1` (up to `5`) | Gives you 20 sample drops from that phase |

## If something goes wrong

| Problem | Fix |
|---|---|
| The game says a mod is missing or incompatible | Check that all four files are there, and that each is the Fabric version for 26.1.2 |
| The world type isn't in the list | `oneblock-point-blank.jar` or Fabric API isn't in the `mods` folder |
| You get dirt and wood but no guns | Vic's Point Blank or GeckoLib is missing |
| "This is not a One Block world" | Create a new world with the One Block: Point Blank type |
| "Unknown function" | The mod didn't load. Check the `mods` folder and restart |
| The countdown stops at 10 seconds | A deathmatch needs 2 players. Use `deathmatch_start` to play alone |
| "Pick up your loot first" | Too many items are lying near the block. Collect them |
| A friend can't join | They need the same four files, in the same versions |

[SETUP.md](SETUP.md) covers servers, content packs and changing the settings.

## For developers

- Every change to `main` is built and checked by GitHub.
- To run the full test, go to **Actions > Build > Run workflow** and tick the server test. It starts a real Fabric server with simulated players. Ticking it means you accept the [Minecraft EULA](https://aka.ms/MinecraftEULA).
- To publish an update, run the same workflow with a new version number, such as `1.2.0`.
- `builder/settings.json` holds the phases, drop chances and deathmatch timing. `builder/arsenal.json` holds each gun's tier and ammo.
- `tools/make_arena.py` draws the arena. Run it, then rebuild, to change the design.
- Don't upload Point Blank, GeckoLib or content packs here. They belong to their authors.
