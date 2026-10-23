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

// Player is car 0, car 1 is in the same class. Each step moves time on by dt and puts both cars at a lap position.
const r2 = {};
let t = 100;
const step = (dt, me, other) => { t += dt; p[T + 'SessionTime'] = t; p[T + 'CarIdxLapDistPct'] = [me, other]; return [0, 1, 2].map(i => nf.nfSecColor(r2, i)); };
// Cars land exactly on sector starts (0, 0.3, 0.6), so each sector time is just the time between steps.
let c = step(0.05, 0.55, 0.55);       // joined mid-lap in sector 1
assert.deepStrictEqual(c, [TODO, NOW, TODO]);
c = step(1, 0.6, 0.6);                // both enter sector 2: sector 1 was partial, so no colour
assert.deepStrictEqual(c, [TODO, TODO, NOW]);
c = step(30, 0, 0);                   // sector 2 in 30s each: a tie with the class best is purple
assert.deepStrictEqual(c, [TODO, TODO, NU.purple]);
c = step(1, 0.1, 0.1);                // finished lap held for 4s
assert.deepStrictEqual(c, [TODO, TODO, NU.purple]);
c = step(4, 0.2, 0.2);                // hold over: back to the current lap
assert.deepStrictEqual(c, [NOW, TODO, TODO]);
c = step(5, 0.3, 0.3);                // sector 0 in 10s each
c = step(12, 0.6, 0.6);               // sector 1 in 12s each
assert.deepStrictEqual(c, [NU.purple, NU.purple, NOW]);
c = step(20, 0.9, 0);                 // car 1 sector 2 in 20s: new class best
c = step(5, 0, 0.1);                  // your sector 2 in 25s: beats your 30 but not the class 20
assert.strictEqual(c[2], NU.green, 'personal best but not class best is green: ' + c);
c = step(5, 0.2, 0.2);
c = step(5, 0.3, 0.3);                // your sector 0 in 10s: equal to the class best, purple again
c = step(14, 0.6, 0.6);               // your sector 1 in 14s: slower than your 12 -> yellow
assert.deepStrictEqual(c, [NU.purple, NU.absOn, NOW]);

// A jump (tow, reset) drops the lap so far.
c = step(1, 0.1, 0.7);
assert.deepStrictEqual(c, [NOW, TODO, TODO]);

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
