# _Niftyfi.sh Test

A small debug strip showing iRacing's raw lap values, for checking why a lap or run doesn't count:

- **LapDistPct** (4 decimals): where you are on the lap. On hillclimbs it's above 1 behind the start line and past the finish.
- **LapCompleted** (raw): laps iRacing has counted.
- **LapLastLapTime** (seconds, 4 decimals): iRacing's last lap time. -1 or 0 before the first lap.

The layout comes from `build/build_test.py`. No JavaScript file: the values are read straight from SimHub.
