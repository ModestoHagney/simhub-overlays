# SimHub overlays

My iRacing overlays for SimHub, plus the scripts that generate them.

| Folder | What it is |
|---|---|
| `_Niftyfi.sh Relative` | Relative overlay (717 × 393): relative, top and bottom bars, car settings, flag pop-out |
| `_Niftyfi.sh Fuel` | Fuel overlay (358 × 116): race fuel and pit window, the fuel the race needs in practice and in the menu, tyres |
| `_Niftyfi.sh Rejoin` | Rejoin / pit exit pop-up and pit speed guide (fixed 1000 × 120 frame) |
| `build` | Python scripts that write the `.djson` dashboard files. Edit these, not the `.djson` |
| `plugin-settings` | Copies of the Control Mapper and Mode Switch settings the overlays rely on |
| `previews` | HTML mock-ups used while designing |

The design rules are in `_Niftyfi.sh Relative/Niftyfish-Design-Spec.md`.

## How SimHub finds them

The overlay folders live here. SimHub's `DashTemplates` folder has a folder link (junction) to each one.
On a new PC, or after a SimHub reinstall, close SimHub and run `link-into-simhub.cmd`.

Before uninstalling SimHub, delete the two links from `DashTemplates` first.

## Rebuilding

```bash
python build/build_relative.py
```

```bash
python build/build_rejoin.py
```

```bash
python build/build_fuel.py
```

The fuel sums and the relative's sector colours can be checked without SimHub:

```bash
node build/check_fuel.js
node build/check_sectors.js
```

Reopen the dashboard in SimHub afterwards. The logic lives in each overlay's `JavascriptExtensions` folder and is edited by hand.

Needs the benofficial2 plugin, iRacing Extra Properties for the sector points, and Donutz Mode Switch for the thumb-wheel labels.
