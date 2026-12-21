# _Niftyfi.sh Relative

717 × 393. One panel: a top bar, the middle (which changes with the session), and a bottom row with conditions and lap times. It sits on the overlay's bottom edge, so the shorter test drive panel leaves the top empty. A flag pops out on the right.

Pictures are rendered from the built overlay with made-up drivers.

## Race

![Race](previews/race.png)

- **Top bar:** strength of field, time left (hidden in a lap race), lap, position, the corner you're in, incidents. Incidents flash after a new one and get an outline at 75% of the limit.
- **Rows:** class leader, then three cars ahead and three behind. Position tab, places gained, number, name, PIT / OUT / TOW, radio, licence, iRating and its change, tyre, last lap, gap.
- **Bottom row:** track and air temperature, rubber, wetness, wind relative to the car, class best, your best, current lap with a sector strip, and the delta to your last lap ("vs Last").

## Practice and open qualifying

![Practice in the rain](previews/practice-rain.png)

Same as a race without the lap counter. In practice, your own row's gap shows how far your best lap is from your optimal (your best sectors added up), in purple.

In the rain, Usage turns into Rain % and the Wet cell shows six pips for how wet the track is. It fills blue when race control declares it wet.

## Lone qualifying

![Lone qualifying](previews/lone-quali.png)

The class leader with the gap to you, then the drivers just above and below your time, then your last lap against your best.

## Test drive

![Test drive](previews/test-drive.png)

The lap in progress, your last three laps, and your best lap at the bottom. Each lap has a chip per sector: purple is your best in that sector, green was a best when you set it, yellow is slower. Times show in the chips when they fit (up to 9 sectors); on tracks with more, like the Nürburgring, it's colours only. The right-hand columns are the gap to your best lap and incidents on that lap.

The bottom row shows Optimal instead of Class best. The top bar shows laps, time, incidents this lap and in total.

Hillclimbs work too. A run you abort or reset keeps the sectors it finished, with the rest left empty (lap 2 here):

![Hillclimb test drive](previews/hillclimb.png)

Laps are only recorded while the overlay is showing.

## Where the data comes from

- benofficial2's plugin: relative, standings, strength of field, licence, iRating.
- iRacing Extra Properties: sector start points. If the sector strip and chips never appear, that plugin isn't running.
- Corner names: Crew Chief's track data, baked into `JavascriptExtensions/NiftyfishCorners.js` by `build/build_corners.py`. Crew Chief is only needed to rebuild that file.
- Everything else is iRacing telemetry through SimHub.

The layout comes from `build/build_relative.py`. The logic is in `JavascriptExtensions/Niftyfish.js`.
