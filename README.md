# One Block: Point Blank

A Minecraft 26.1.2 Fabric modpack. You start on one block. Each time you break it, it comes back and pays out guns, matching ammo, attachments and gear from Vic's Point Blank, across five phases. Every 30 minutes, all players are pulled into a deathmatch arena with a closing border.

**Players:** download `OneBlockPointBlank.zip` from Releases and follow [SETUP.md](SETUP.md).

## How this repo works

| You do this | GitHub does this |
|---|---|
| Change a file on `main` | Builds the jar and checks every command, ID and drop table |
| Actions > Build > Run workflow, tick the server test | Also starts a real Fabric server with Point Blank, breaks the block, confirms every gun, ammo type and attachment exists, and has two simulated players fight a deathmatch |
| Run workflow with a version such as `1.0.0` | Also publishes a release with the finished download |

Ticking the server test means you accept the [Minecraft EULA](https://aka.ms/MinecraftEULA).

## What to edit

| File | What it changes |
|---|---|
| `builder/settings.json` | Phases, drop chances, block faces, survival items, deathmatch timing |
| `builder/arsenal.json` | Which tier each gun is in, and its ammo |
| `builder/template/data/obpb/function/` | The One Block engine |

## Content packs

Don't upload Point Blank, GeckoLib or content pack zips here: they belong to their authors, and `.gitignore` keeps them out. The GitHub build covers the base mod's guns. To add content pack guns, run `Build Pools.bat` on your own PC with the packs in `pointblank/`.

## Finish line

- [ ] The first build has a green tick
- [ ] The server test has a green tick
- [ ] You have played phases 1 to 5 yourself: reloading and firing can't be tested by GitHub
- [x] Version 1.0.0 is released
