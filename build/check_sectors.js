// Checks the relative's sector colours outside SimHub: node build/check_sectors.js
const fs = require('fs'), path = require('path'), assert = require('assert');
const src = fs.readFileSync(path.join(__dirname, '..', '_Niftyfi.sh Relative', 'JavascriptExtensions', 'Niftyfish.js'), 'utf8');

const T = 'DataCorePlugin.GameRawData.Telemetry.', S = 'DataCorePlugin.GameRawData.SessionData.', X = 'IRacingExtraProperties.Sector_';
const p = {
    [S + 'WeekendInfo.TrackName']: 'limerock', [X + '01_SectorStartPct']: 0,
    [X + '02_SectorStartPct']: 0.3, [X + '03_SectorStartPct']: 0.6, [X + '04_SectorStartPct']: 0,  // unused slot
    [T + 'SessionNum']: 0, [T + 'PlayerCarIdx']: 0, [T + 'CarIdxClass']: [7, 7],
};
const $prop = k => (k in p ? p[k] : null);
const isnull = (v, d) => (v == null ? d : v);
const format = (n, f) => String(n).padStart(f.length, '0');
const nf = new Function('$prop', 'isnull', 'format', src + '\nreturn { NF, nfSecColor, nfSecLeft, nfSecWidth, nfSecVisible };')($prop, isnull, format);
const NU = nf.NF;
const NOW = '#8C8FA4BF', TODO = '#993A424D';

// Player is car 0, car 1 is in the same class. Cars move in 0.05s frames, so crossings land where they would live.
const r2 = {}, pos = [-1, -1];  // -1: not on track
let t = 100;
p[T + 'CarIdxOnPitRoad'] = [false, false];
const frame = dt => { t += dt; p[T + 'SessionTime'] = t; p[T + 'CarIdxLapDistPct'] = pos.slice(); return [0, 1, 2].map(i => nf.nfSecColor(r2, i)); };
// Drives car c forward to pct `to` over `secs`.
const drive = (c, to, secs) => {
    const from = pos[c], d = ((to - from) % 1 + 1) % 1, k = Math.ceil(secs / 0.05);
    let col;
    for (let j = 1; j <= k; j++) { pos[c] = j === k ? to : (from + d * j / k) % 1; col = frame(secs / k); }
    return col;
};
// Car c comes on track just before the line, drives one lap with these sector times, then leaves.
const lap = (c, secs) => {
    pos[c] = 0.99; frame(0.05); drive(c, 0, 0.2);
    let col;
    [0.3, 0.6, 0].forEach((to, i) => { col = drive(c, to, secs[i]); });
    pos[c] = -1; frame(0.05);
    return col;
};
const G = NU.green, P = NU.purple, Y = NU.absOn;

// Joined mid-lap: the partial sector gets no colour.
pos[0] = 0.55;
assert.deepStrictEqual(frame(0.05), [TODO, NOW, TODO]);
assert.deepStrictEqual(drive(0, 0.6, 1), [TODO, TODO, NOW]);
assert.deepStrictEqual(drive(0, 0, 20), [TODO, TODO, G], 'first time with nobody to beat is green, not purple');
assert.deepStrictEqual(drive(0, 0.1, 1), [TODO, TODO, G], 'finished lap held for 4s');
assert.deepStrictEqual(drive(0, 0.2, 4), [NOW, TODO, TODO], 'hold over: back to the current lap');
pos[0] = -1; frame(0.05);

assert.deepStrictEqual(lap(0, [20, 20, 19.9]), [G, G, G], 'your first lap alone is green');
lap(1, [18, 25, 19]);
assert.deepStrictEqual(lap(0, [17, 21, 19.5]), [P, Y, G], 'beat car 1 and yourself = purple, slower than you = yellow, your best only = green');

// One blank frame, then SessionNum as text: neither is a new session, so the bests stay.
p[T + 'SessionTime'] = null; [0, 1, 2].map(i => nf.nfSecColor(r2, i));
p[T + 'SessionNum'] = '0';
assert.deepStrictEqual(lap(0, [17.5, 20.5, 19.2]), [Y, Y, G], 'bests survive a blank frame');

// Pit road in sector 1: no time for it.
pos[0] = 0.99; frame(0.05); drive(0, 0, 0.2); drive(0, 0.3, 16);
p[T + 'CarIdxOnPitRoad'] = [true, false]; drive(0, 0.45, 10);
p[T + 'CarIdxOnPitRoad'] = [false, false]; drive(0, 0.6, 5);
assert.deepStrictEqual(drive(0, 0, 19.1), [P, TODO, G], 'a sector with pit road in it gets no colour');
pos[0] = -1; frame(0.05);

// SimHub missed 2s in sector 1: no time for it.
pos[0] = 0.99; frame(0.05); drive(0, 0, 0.2); drive(0, 0.3, 18); drive(0, 0.4, 3);
pos[0] = 0.45; frame(2);
drive(0, 0.6, 3);
assert.deepStrictEqual(drive(0, 0, 19.05), [Y, TODO, G], 'a sector with missed frames gets no colour');
pos[0] = -1; frame(0.05);

// No class data: nothing recorded, so no purple from an empty class.
p[T + 'CarIdxClass'] = null;
assert.deepStrictEqual(lap(0, [30, 30, 30]), [TODO, TODO, TODO]);
p[T + 'CarIdxClass'] = [7, 7];

// A jump (tow, reset) drops the lap so far.
pos[0] = 0.5; frame(5);
pos[0] = 0.1;
assert.deepStrictEqual(frame(0.05), [NOW, TODO, TODO]);

// Equal widths, whole pixels, fixed gap, only as many slots as the track has sectors.
const L = { secX: 511, secW: 140, secGap: 2 };
const lefts = [0, 1, 2].map(i => nf.nfSecLeft(r2, i)), widths = [0, 1, 2].map(i => nf.nfSecWidth(r2, i));
lefts.forEach((l, i) => assert(Number.isInteger(l) && Number.isInteger(widths[i])));
assert.strictEqual(lefts[0], L.secX);
assert.strictEqual(lefts[2] + widths[2], L.secX + L.secW);
assert.strictEqual(lefts[1] - (lefts[0] + widths[0]), L.secGap);
assert(nf.nfSecVisible(r2, 2) && !nf.nfSecVisible(r2, 3));

// Extra Properties not ready when the track loads: no strip, then it appears once they fill in.
const r3 = {}, saved = p[X + '02_SectorStartPct'];
delete p[X + '02_SectorStartPct'];
assert(!nf.nfSecVisible(r3, 0), 'no strip without sector points');
p[X + '02_SectorStartPct'] = saved;
r3.sTried -= 2000;  // a second later
assert(nf.nfSecVisible(r3, 2) && !nf.nfSecVisible(r3, 3), 'strip appears once the sector points arrive');

console.log('sectors ok');
