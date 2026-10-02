import json
import os
import re

SRC = r"C:\Program Files (x86)\Britton IT Ltd\CrewChiefV4\trackLandmarksData.json"
# The overlay folders live in this repo; SimHub sees them through folder links in DashTemplates.
REPO = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
OUT = os.path.join(REPO, "_Niftyfi.sh Relative", "JavascriptExtensions", "NiftyfishCorners.js")

TURN = re.compile(r"^turn_?(\d+[a-z]?)$", re.I)


def pretty(key):
    return re.sub(r"[,|]", "", key.replace("_", " ")).strip().title()


def encode(landmarks):
    out = []
    for lm in landmarks:
        names = lm.get("landmarkNames") or []
        turn = next((TURN.match(n).group(1) for n in names if TURN.match(n)), "")
        name = next((pretty(n) for n in names if not TURN.match(n)), "")
        start = lm.get("distanceRoundLapStart", 0)
        end = lm.get("distanceRoundLapEnd", 0)
        if (not name and not turn) or start == end:
            continue
        out.append("%d,%d,%s,%s" % (start, end, name, turn))
    return "|".join(out)


with open(SRC, encoding="utf-8-sig") as f:
    data = json.load(f)["trackLandmarksData"]

tracks = {}
for entry in data:
    landmarks = entry.get("trackLandmarks")
    if not landmarks:
        continue
    names = []
    if entry.get("irTrackName"):
        names.append(entry["irTrackName"])
    names += entry.get("irTrackNames") or []
    encoded = encode(landmarks)
    if not encoded:
        continue
    for n in names:
        tracks[n.strip().lower()] = encoded

with open(OUT, "w", encoding="utf-8") as f:
    f.write("// Corner names converted from Crew Chief's trackLandmarksData.json.\n")
    f.write("// Per track: start metres, end metres, name, turn number; corners separated by |.\n")
    f.write("const NF_CORNERS = ")
    json.dump(tracks, f, ensure_ascii=True, separators=(",", ":"), sort_keys=True)
    f.write(";\n")

print("tracks with corners: %d" % len(tracks))
