# _Niftyfi.sh Fuel

358 × 206, at the same scale as the relative. One panel: two fuel rows and the tyres on top, the car's in-car settings underneath. It sits on the overlay's bottom edge and gets shorter for cars with fewer settings.

Pictures are rendered from the built overlay with sample data.

## Fuel

![Fuel, tyres and settings](previews/fuel-settings.png)

- **Row 1:** tank bar, fuel, per lap, last lap, laps left, and in a race the finish margin in laps (red background when you're short).
- **Row 2, race:** estimated fuel to add against the amount set in the pit menu, stops, target per lap to make it without stopping, and the average of the last 5 laps. A pit window bar sits underneath.
- **Row 2, practice and the menu:** the fuel needed for common race lengths (15 to 60 minutes) at your current pace.
- **Tyres:** wear per corner and the compound.

Data comes from benofficial2's fuel calculator. Set its "Recent Consumption History (laps)" to 5 so Avg 5 is what it says.

## Settings

![One row of settings](previews/fuel-one-row.png)

Every in-car setting the car has (TC, ABS, brake bias, ARB, and so on), centred. More than 6 split into two rows, with the extra one on top (7 becomes 4 + 3, as in the first picture). A car with one row (a GT3 here) gets a shorter panel.

- **Orange bar** on the left or right edge of a cell: the setting your left or right thumb wheel is on.
- **Amber:** just changed. **Yellow fill:** ABS working.
- **Orange cell** over the settings: the Mode Switch lists for this car don't match what it has. It says which dial is wrong and lists the mode numbers to set (e.g. "Set both dials / 3,7,8"). See the main README for the Mode Switch setup.

The settings need Donutz Mode Switch to know which setting each thumb wheel is on. Without it, the values still show.

The layout comes from `build/build_fuel.py`. The logic is in `JavascriptExtensions/NiftyfishFuel.js` and `NiftyfishSettings.js`.
