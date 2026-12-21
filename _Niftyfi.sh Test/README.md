# _Niftyfi.sh Test

A small debug strip showing iRacing's raw lap and throttle values, for checking why a lap or run doesn't count and whether TC is cutting power.

Pictures are rendered from the built overlay with sample data.

![Test strip](previews/test.png)

- **LapDistPct** (4 decimals): where you are on the lap. On hillclimbs it's above 1 behind the start line and past the finish.
- **LapCompleted** (raw): laps iRacing has counted.
- **LapLastLapTime** (seconds, 4 decimals): iRacing's last lap time. -1 or 0 before the first lap.
- **ThrottleRaw** and **Throttle** (4 decimals): the throttle you press and the throttle the car gets. If they split while you're flat out of a slow corner, TC is cutting power.

The layout comes from `build/build_test.py`. No JavaScript file: the values are read straight from SimHub.
