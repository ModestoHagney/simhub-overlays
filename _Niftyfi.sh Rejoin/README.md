# _Niftyfi.sh Rejoin

Fixed 1000 × 120 frame with two parts: a traffic pop-up in the centre and a pit speed guide on the left. Each only shows when it has something to say.

Pictures are rendered from the built overlay with sample data.

## Rejoining

![Rejoin](previews/rejoin.png)

After a spin or an off: CLEAR, CARE or WAIT, the car coming, how many more are behind it, and the gap, with a bar that shrinks as the car closes in. Green (clear) over 3.5 s, orange (care) 1.5 to 3.5 s, red (wait) under 1.5 s. These match benofficial2's rejoin helper, which should be set to the same gaps. Goes green for 1.5 s, then hides.

Hidden before the green flag, under caution, while towed, in replays and when iRacing's UI is hidden.

## Leaving the pits

![Leaving the pits](previews/pit-exit.png)

The pop-up warns of cars coming as you leave your box: clear over 5 s, care 2.5 to 5 s, wait under 2.5 s. Cars in the pits are ignored. Here #22 is 3.2 s back with one more car behind it.

The guide shows your speed against the limit, the limiter (green: you pressed it, yellow: iRacing's auto limiter), and the distance to the exit line, with a bar that closes in from both ends.

## Pit entry

![Pit entry](previews/pit-entry.png)

From the first pit entry line: distance to pit road, then to your box, then to the exit. The box is blue at or under the limit, orange over, red more than 5 over. Here the limiter is off and you're 3 over.

After the exit line it hides, unless the limiter is still on: then it flashes (also if you press it by mistake on track).

Pit entry and exit distances come from iRacing Extra Properties.

The layout comes from `build/build_rejoin.py`. The logic is in `JavascriptExtensions`.
