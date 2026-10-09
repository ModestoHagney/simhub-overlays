// Checks the fuel overlay's practice and menu sums outside SimHub: node build/check_fuel.js
const fs = require('fs'), path = require('path'), assert = require('assert');
const src = fs.readFileSync(path.join(__dirname, '..', '_Niftyfi.sh Fuel', 'JavascriptExtensions', 'NiftyfishFuel.js'), 'utf8');

const B = 'benofficial2.', T = 'DataCorePlugin.GameRawData.Telemetry.', S = 'DataCorePlugin.GameRawData.SessionData.';
const base = {
    [B + 'iRacingRunning']: true, [B + 'FuelCalc.Tracker.ValidLapCount']: 6, [B + 'FuelCalc.ConsumptionPerLapAvg']: 2.84,
    [B + 'FuelCalc.MaxFuel']: 120, [B + 'FuelCalc.MaxFuelAllowed']: 120, [B + 'FuelCalc.BestLapTime']: '00:01:32.4000000',
    [B + 'FuelCalc.ExtraConsumptionPct']: 1, [B + 'FuelCalc.ExtraLaps']: 0, [B + 'FuelCalc.FuelReserveLiters']: 0.5,
    [B + 'FuelCalc.SetupFuelLevel']: 60, [S + 'DriverInfo.DriverCarFuelMaxLtr']: 120,
};
const session = (i, num, type, laps, time) => ({
    [S + 'SessionInfo.Sessions' + i + '.SessionNum']: num, [S + 'SessionInfo.Sessions' + i + '.SessionType']: type,
    [S + 'SessionInfo.Sessions' + i + '.SessionLaps']: laps, [S + 'SessionInfo.Sessions' + i + '.SessionTime']: time,
});
const event = (raceLaps, raceTime) => Object.assign({}, session('01', 0, 'Practice', 'unlimited', '1200.0000 sec'),
    session('02', 1, 'Lone Qualify', '2', '480.0000 sec'), session('03', 2, 'Race', raceLaps, raceTime));

function run(props) {
    const p = Object.assign({}, base, props);
    const $prop = k => (k in p ? p[k] : null);
    const isnull = (v, d) => (v == null ? d : v);
    const format = (n, f) => String(n).padStart(f.length, '0');
    const names = [...src.matchAll(/^function (fu\w+)\(/gm)].map(m => m[1]);
    return new Function('$prop', 'isnull', 'format', src + '\nreturn {' + names.join(',') + '};')($prop, isnull, format);
}
const near = (a, b) => assert(Math.abs(a - b) < 0.05, a + ' != ' + b);

// Practice in a 25-lap race event: 2.84 * 1.01 * (25 + formation lap) + 0.5 reserve = 75.1, no stop.
let f = run(Object.assign(event('25', 'unlimited'), { [B + 'Session.Practice']: true, [T + 'SessionNum']: 0 }));
assert(f.fuShow() && f.fuInPractice() && !f.fuInRace() && !f.fuMenu() && f.fuHasRace());
assert.strictEqual(f.fuRaceLapsText(), '25'); near(f.fuRaceNeed(), 75.08); assert.strictEqual(f.fuRaceStopsText(), '0');
assert.strictEqual(f.fuNote(), '25 laps'); assert.strictEqual(f.fuCell5Label(), 'Avg 5');

// Menu in qualifying of a 45-minute race: 2700 / 92.4 -> 30 laps, 89.4 needed; setup 60 is short.
f = run(Object.assign(event('unlimited', '2700.0000 sec'), { [B + 'Session.Qual']: true, [B + 'Session.SessionScreen']: true, [T + 'SessionNum']: 1 }));
assert(f.fuShow() && f.fuMenu() && !f.fuInCar());
assert.strictEqual(f.fuRaceLapsText(), '~30'); near(f.fuRaceNeed(), 89.42); assert.strictEqual(f.fuNote(), '45 min · lap 1:32.4');
assert.strictEqual(f.fuSetupColor(), '#FFFF8C00');

// Same race, 50 tank: one stop, and a full tank is green.
f = run(Object.assign(event('unlimited', '2700.0000 sec'), { [B + 'Session.Race']: true, [B + 'Session.SessionScreen']: true, [T + 'SessionNum']: 2,
    [B + 'FuelCalc.MaxFuel']: 50, [B + 'FuelCalc.MaxFuelAllowed']: 50, [S + 'DriverInfo.DriverCarFuelMaxLtr']: 50, [B + 'FuelCalc.SetupFuelLevel']: 50 }));
assert(f.fuMenu()); assert.strictEqual(f.fuRaceStopsText(), '1'); assert.strictEqual(f.fuSetupColor(), '#FF3DDC84');

// Race under way: the menu block goes, on track it is the race layout.
f = run(Object.assign(event('25', 'unlimited'), { [B + 'Session.Race']: true, [B + 'Session.RaceStarted']: true, [B + 'Session.SessionScreen']: true, [T + 'SessionNum']: 2 }));
assert(!f.fuShow());
f = run(Object.assign(event('25', 'unlimited'), { [B + 'Session.Race']: true, [B + 'Session.RaceStarted']: true, [T + 'SessionNum']: 2 }));
assert(f.fuInRace() && !f.fuInPractice()); assert.strictEqual(f.fuCell5Label(), 'Finish');

// Qualifying on track: hidden, as before.
f = run(Object.assign(event('25', 'unlimited'), { [B + 'Session.Qual']: true, [T + 'SessionNum']: 1 }));
assert(!f.fuShow());

// Lone practice: no race, five lengths. 30 min -> 20 laps -> 60.7; with a 50 tank that is orange.
f = run(Object.assign(session('01', 0, 'Practice', 'unlimited', 'unlimited'), { [B + 'Session.Practice']: true, [T + 'SessionNum']: 0 }));
assert(f.fuInPractice() && !f.fuHasRace());
assert.strictEqual(f.fuLenLabel(2), '30 m'); near(f.fuLenNeed(2), 60.74); assert.strictEqual(f.fuLenColor(2), '#FFE6E8EB');
assert.strictEqual(f.fuNote(), 'Fuel for race length · lap 1:32.4');
f = run(Object.assign(session('01', 0, 'Practice', 'unlimited', 'unlimited'), { [B + 'Session.Practice']: true, [B + 'FuelCalc.MaxFuelAllowed']: 50 }));
assert.strictEqual(f.fuLenColor(2), '#FFFF8C00'); assert.strictEqual(f.fuLenColor(0), '#FFE6E8EB');

// No clean laps yet: dashes, and the note says why.
f = run(Object.assign(event('25', 'unlimited'), { [B + 'Session.Practice']: true, [B + 'FuelCalc.Tracker.ValidLapCount']: 0 }));
assert.strictEqual(f.fuRaceNeedText(), '–'); assert.strictEqual(f.fuRaceStopsText(), '–'); assert.strictEqual(f.fuNote(), '25 laps · no laps yet');

console.log('fuel checks passed');
