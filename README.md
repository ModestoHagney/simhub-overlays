# SimHub overlays

iRacing overlays for SimHub in the Niftyfi.sh style (slate rounded blocks that float on the game, Chakra Petch font, nothing jumps around), plus the scripts that generate them.

![Relative in a race](_Niftyfi.sh%20Relative/previews/race.png)

| Overlay | What it is |
|---|---|
| [`_Niftyfi.sh Relative`](_Niftyfi.sh%20Relative/README.md) | Relative, with a different middle in a test drive (your laps and sectors) and lone qualifying. Conditions, lap times, flag pop-out. 717 × 393 |
| [`_Niftyfi.sh Fuel`](_Niftyfi.sh%20Fuel/README.md) | Fuel, pit window and tyres, plus the car's in-car settings and which one each thumb wheel is on. 358 × 206 |
| [`_Niftyfi.sh Rejoin`](_Niftyfi.sh%20Rejoin/README.md) | Rejoin / pit exit pop-up and pit speed guide. 1000 × 120 |
| [`_Niftyfi.sh Test`](_Niftyfi.sh%20Test/README.md) | Debug strip with iRacing's raw lap values |

Each overlay's folder has a README with pictures of it in each session.

## What you need

- **SimHub**, with iRacing as the game. Built on SimHub 9.13.
- **benofficial2's iRacing plugin** ([fixfactory/bo2-official-overlays](https://github.com/fixfactory/bo2-official-overlays)). Required: the relative, standings, fuel calculator and rejoin helper all come from it.
- **iRacing Extra Properties** (RSC), from the "Plugins Only" section of [RomainRob's collection](https://www.simhubdash.com/community-2/dashboard-templates/romainrobs-collection/). Needed for sector points (relative) and pit entry and exit distances (rejoin). Without it the sector strip and test drive chips don't show.
- **Donutz Mode Switch** ([DonutzAndCoffee/DonutzSwitchModePlugin](https://github.com/DonutzAndCoffee/DonutzSwitchModePlugin)). Optional: only the fuel overlay's settings use it, to show which setting each thumb wheel is on and whether the car's mode lists are set up.
- **SimHub's Control Mapper and vJoy**. Optional: only needed to adjust car settings from the wheel through Mode Switch.

The plugin `.dll` files go in the SimHub folder (usually `C:\Program Files (x86)\SimHub`) with SimHub closed. Then turn them on in SimHub's Settings > Plugins.

The font (Chakra Petch) ships in each overlay's `_SHFonts` folder.

## Install

1. Close SimHub.
2. Download this repo (Code > Download ZIP, or `git clone`).
3. Put the overlay folders in SimHub's `DashTemplates` folder (usually `C:\Program Files (x86)\SimHub\DashTemplates`). Either:
   - copy the `_Niftyfi.sh …` folders there, or
   - run `link-into-simhub.cmd` from the repo. It makes a folder link (junction) to each one instead, so pulling updates is enough. It assumes SimHub is in the default folder.
4. Start SimHub. Under Dash Studio > Overlays, turn the overlays on and place them on your screen.

To position them outside a session, set `NF_SETUP` (Niftyfish.js), `FU_SETUP` (NiftyfishFuel.js), `NM_SETUP` (NiftyfishSettings.js) or `NR_SETUP` (NiftyfishRejoin.js) to `true`, reopen the overlay, and set it back to `false` afterwards.

## Plugin settings

- **benofficial2:** set the fuel calculator's "Recent Consumption History (laps)" to 5, so the fuel overlay's Avg 5 is the last 5 laps. Its rejoin helper gaps are set to 3.5 s and 1.5 s.
- **Mode Switch and Control Mapper** (only for the wheel settings):
  - Mode Switch has 28 modes, one in-car setting each, in a fixed order (1 Dash, 2 Dash 2, 3 TC, 4 TC2, … 7 ABS, 8 BB, … 23 ARB F, 24 ARB R, … 28 PS). Each mode's + and − actions are Control Mapper roles (e.g. "TC +"). The full list is in `plugin-settings/DonutzModeSwitcherPlugin.DonutzModeSwitchSettings.json`.
  - Two dials: Switch 1 is the left thumb wheel, Switch 2 the right.
  - Each car gets its own lists in Mode Switch's car mappings, named `IRacing_` plus the car's folder name in `iRacing\cars`, e.g. `IRacing_porsche963gtp` = `[3,4,7,8,11,23,24][3,4,7,8,11,23,24]` (left dial, right dial). The fuel overlay's orange cell tells you the numbers to type for the car you're in.
  - Control Mapper sends the roles to vJoy device 1. In iRacing, bind each in-car adjustment's + and − to those vJoy buttons.
  - The files in `plugin-settings` are copies of my setup, for reference. Copying them over yours replaces your own controller mappings, so set yours up by hand. Only edit these files with SimHub closed: it saves over them when it exits.

## Rebuilding

The `.djson` files are generated. Edit the Python scripts in `build`, not the `.djson`:

```bash
python build/build_relative.py
python build/build_fuel.py
python build/build_rejoin.py
python build/build_test.py
```

The logic lives in each overlay's `JavascriptExtensions` folder and is edited by hand. Reopen the overlay in SimHub afterwards.

`build/render_djson.py` renders a built overlay to an HTML page with sample data, to check a change without SimHub (the pictures in the READMEs come from it). The fuel sums and the relative's sector colours can be checked with `node build/check_fuel.js` and `node build/check_sectors.js`.

The design rules are in `_Niftyfi.sh Relative/Niftyfish-Design-Spec.md`.

## Notes

- Before uninstalling SimHub, delete the folder links from `DashTemplates` first.
- `previews` holds the HTML mock-ups used while designing.
