# _Niftyfi.sh Rejoin

Fixed 1000 × 120 frame with two parts.

- **Rejoin / pit exit pop-up** (centre): CLEAR, CARE or WAIT, the car coming, how many more are behind it, the gap, and a shrinking bar in CARE and WAIT. Shows after a spin or off and when leaving the pits, then hides 1.5 s after it goes green.
  - Rejoin: clear over 3.5 s, care 1.5 to 3.5 s, wait under 1.5 s (benofficial2's rejoin helper, set to those gaps).
  - Pit exit: clear over 5 s, care 2.5 to 5 s, wait under 2.5 s.
  - Hidden before the green flag, under caution, while towed, in replays and when iRacing's UI is hidden.
- **Pit speed guide** (left): speed against the limit, the limiter state, and the distance to pit entry, your box or the exit line, with a bar that closes in as you get there. Flashes if the limiter is still on after the exit line.

Pit entry and exit distances come from iRacing Extra Properties.

The layout comes from `build/build_rejoin.py`. The logic is in `JavascriptExtensions`.
