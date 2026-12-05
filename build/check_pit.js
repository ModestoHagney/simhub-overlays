// Checks the pit guide's stages, labels, flash and bar outside SimHub: node build/check_pit.js
const fs = require('fs'), path = require('path'), assert = require('assert');
const src = fs.readFileSync(path.join(__dirname, '..', '_Niftyfi.sh Rejoin', 'JavascriptExtensions', 'NiftyfishRejoin.js'), 'utf8');
const T = 'DataCorePlugin.GameRawData.Telemetry.', S = 'DataCorePlugin.GameRawData.SessionData.', X = 'IRacingExtraProperties.iRacing_';
const base = {
    'benofficial2.iRacingRunning': true, [T + 'DisplayUnits']: 1, [T + 'PlayerTrackSurface']: 3, [T + 'LapDistPct']: 0.5,
    [S + 'WeekendInfo.TrackPitSpeedLimit']: '60.00 kph', [S + 'WeekendInfo.TrackLength']: '2.00 km',
    [S + 'DriverInfo.DriverPitTrkPct']: 0.97, [X + 'PitEntryTrkPct']: 0.94, [X + 'PitExitTrkPct']: 0.02,
};
function run(props, now) {
    const p = Object.assign({}, base, props);
    const $prop = k => (k in p ? p[k] : null), isnull = (v, d) => (v == null ? d : v), format = String;
    const names = [...src.matchAll(/^function (np\w+)\(/gm)].map(m => m[1]);
    const f = new Function('$prop', 'isnull', 'format', 'Date', src + '\nreturn {' + names.join(',') + '};');
    return f($prop, isnull, format, { ...Date, prototype: Date.prototype, __proto__: null } && function () { this.getTime = () => now; });
}
const surf = s => ({ [T + 'PlayerTrackSurface']: s });
const lim = on => ({ [T + 'EngineWarnings']: on ? 16 : 0 });

// Before the entry line: surface 3, limiter off -> hidden. On -> flashes (500 ms on, 500 off).
let f = run(lim(false), 0); assert.strictEqual(f.npStage(), 'track'); assert(!f.npVisible({}));
assert(run(lim(true), 0).npVisible({})); assert(!run(lim(true), 500).npVisible({}));

// Entry lane, 100 m before pit road: surface 2, not on pit road, nearer the entry than the exit.
f = run({ ...surf(2), [X + 'DistanceToPitEntry']: 100, [T + 'LapDistPct']: 0.9, ...lim(true) }, 500);
assert.strictEqual(f.npStage(), 'entry'); assert.strictEqual(f.npLabel(), 'ENTRY 100 m'); assert(f.npVisible({}));
// Exit line to blue cone: surface 2, off pit road, past the exit line.
f = run({ ...surf(2), [T + 'LapDistPct']: 0.03, ...lim(false) }, 0);
assert.strictEqual(f.npStage(), 'afterExit'); assert.strictEqual(f.npLabel(), 'EXIT'); assert(!f.npVisible({}));
// On pit road: box ahead (box 40 m away, exit 200 m) then past it.
const road = { ...surf(2), [T + 'OnPitRoad']: true, [T + 'LapDistPct']: 0.95, [X + 'DistanceToPitExit']: 200 };
f = run(road, 0); assert.strictEqual(f.npStage(), 'box'); assert.strictEqual(f.npLabel(), 'BOX 40 m');
f = run({ ...road, [T + 'LapDistPct']: 0.99, [X + 'DistanceToPitExit']: 60 }, 0);
assert.strictEqual(f.npStage(), 'exit'); assert.strictEqual(f.npLabel(), 'EXIT 60 m');
// Stall: just BOX, no bar.
f = run({ ...surf(1), [T + 'PlayerCarInPitStall']: true }, 0); assert.strictEqual(f.npLabel(), 'BOX'); assert(!f.npBarVisible());

// Speed colours: under -> blue, 3 over -> orange, 8 over -> red; 60 km/h target text.
const sp = kph => ({ [T + 'Speed']: kph / 3.6, ...surf(2), [T + 'OnPitRoad']: true });
assert.strictEqual(run(sp(58), 0).npSpeedState(), 0); assert.strictEqual(run(sp(63), 0).npSpeedState(), 1);
assert.strictEqual(run(sp(68), 0).npSpeedState(), 2);
f = run(sp(58), 0); assert.strictEqual(f.npTargetText(), '/ 60'); assert.strictEqual(f.npSpeedText(), '58');

// Limiter pill: off = clear, you = green, auto = yellow.
assert.strictEqual(run(lim(false), 0).npPillBg(), '#00000000');
assert.strictEqual(run({ ...lim(true), [T + 'dcPitSpeedLimiterToggle']: true }, 0).npPillBg(), '#FF4FE08F');
assert.strictEqual(run(lim(true), 0).npPillBg(), '#FFFFE485');

// Bar: starts empty, fills as the distance closes, each half is up to half the track.
const root = {};
f = run({ ...road, [X + 'DistanceToPitEntry']: 0 }, 0);
const at = d => run({ ...surf(2), [X + 'DistanceToPitEntry']: d, [T + 'LapDistPct']: 0.9 }, 0).npBarW(root, 200);
assert.strictEqual(at(100), 1); assert.strictEqual(at(50), 50); assert.strictEqual(at(0), 100);
console.log('pit guide checks passed');
