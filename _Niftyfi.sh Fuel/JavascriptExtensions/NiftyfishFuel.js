// Niftyfi.sh Fuel: replaces iRacing's fuel widget.
// Race: fuel, finish, what to add, pit window. Practice: fuel, and the fuel the race needs.
// Menu (out of the car, until the race starts): the fuel the race needs against what the setup holds.
// Data: benofficial2's fuel calculator (FuelCalc.*), iRacing's session list and pit service (what's set to add).
// Stateless: every value is worked out fresh each frame.

const FU_MIN_LAPS = 2;        // valid laps before showing calculated values
const FU_SAVE_MAX = 0.10;     // show Target only when the saving needed is at most 10%
const FU_WARN_LAPS = 5;       // tank bar orange below this many laps of fuel
const FU_LOW_LAPS = 2;        // whole row 1 red below this many laps of fuel
const FU_LENGTHS = [15, 20, 30, 45, 60];   // race lengths (minutes) shown when the event has no race
const FU_MINUS = '−';

const FU_TEL = 'DataCorePlugin.GameRawData.Telemetry.';
const FU_SES = 'DataCorePlugin.GameRawData.SessionData.';
const FU = {
    panel: '#D90F1318', alert: '#D9CC3333', clear: '#00000000',
    text: '#FFE6E8EB', dim: '#FF9AA3AD', label: '#FF8A939E', ink: '#FF15181C',
    green: '#FF3DDC84', red: '#FFFF6B5E', orange: '#FFFF8C00', cyan: '#FF33C3D6',
    track: '#2E8FA4BF', win: '#808FA4BF',
    white: '#FFFFFFFF', white75: '#BFFFFFFF', white25: '#40FFFFFF', white20: '#33FFFFFF',
};

function fuBool(p) { return isnull($prop(p), false) == true; }
function fuNum(v) { const n = parseFloat(v); return isFinite(n) ? n : 0; }
function fuCalc(n) { return fuNum($prop('benofficial2.FuelCalc.' + n)); }
function fuTel(n) { return $prop(FU_TEL + n); }

// ---------- session ----------

// Setup mode: show the overlay all the time (even outside a session) to size and position it in SimHub.
const FU_SETUP = false;

function fuOn() { return fuBool('benofficial2.iRacingRunning'); }
function fuRaceSession() { return fuBool('benofficial2.Session.Race'); }
function fuDriving() {
    return fuOn() && !fuBool('benofficial2.Session.SessionScreen') && !fuBool(FU_TEL + 'IsReplayPlaying');
}
function fuInRace() { return FU_SETUP || (fuDriving() && fuRaceSession()); }
// Practice, qualifying, warm-up and testing.
function fuInPractice() { return !FU_SETUP && fuDriving() && !fuRaceSession(); }
function fuInCar() { return fuInRace() || fuInPractice(); }
// Out of the car in any session, until the race starts.
function fuMenu() {
    return !FU_SETUP && fuOn() && fuBool('benofficial2.Session.SessionScreen')
        && !(fuRaceSession() && fuBool('benofficial2.Session.RaceStarted'));
}
// iRacing's UI hidden (camera state bit 8): hide the overlay with it.
function fuUiHidden() { return (fuNum(fuTel('CamCameraState')) & 8) != 0; }
function fuShow() { return FU_SETUP || ((fuInCar() || fuMenu()) && !fuUiHidden()); }

function fuPerLap() { return fuCalc('ConsumptionPerLapAvg'); }
function fuReady() { return fuCalc('Tracker.ValidLapCount') >= FU_MIN_LAPS && fuPerLap() > 0; }
function fuLapsLeft() { return fuCalc('RemainingLaps'); }   // laps of fuel in the tank

// Laps raced so far, including how far round the current lap.
function fuLapsDone() { return fuNum(fuTel('LapCompleted')) + fuNum(fuTel('LapDistPct')); }
function fuLapsToGo() { return Math.max(0, fuCalc('EstimatedTotalLaps') - fuLapsDone()); }

function fuLow() { return fuReady() && fuLapsLeft() < FU_LOW_LAPS; }
function fuStopNeeded() { return fuReady() && fuCalc('ExtraFuelAtFinish') < 0; }

function fuSigned(v, dp) { return (v >= 0 ? '+' : FU_MINUS) + Math.abs(v).toFixed(dp); }

// ---------- panel ----------
// The settings rows (NiftyfishSettings.js) sit under the fuel rows. The panel is anchored to the bottom of the
// overlay, so with fewer settings rows everything moves down instead of leaving a gap.
const FU_SET_STEP = 43;   // one settings row and its gap (build_fuel.py SET_STEP)
const FU_NO_SET = 90;     // the whole settings section (build_fuel.py H - FUEL_H)

function fuShift(root) { const r = nmRows(root); return r === 0 ? FU_NO_SET : (2 - r) * FU_SET_STEP; }
function fuTop(root, y) { return y + fuShift(root); }

// ---------- row 1 ----------

function fuRow1Alert() { return fuLow() ? FU.alert : FU.clear; }
function fuLabelColor() { return fuLow() ? FU.white75 : FU.label; }
function fuDivColor() { return fuLow() ? FU.white25 : '#FF2A313A'; }
function fuPlain() { return fuLow() ? FU.white : FU.text; }
function fuDimOr(ready) { return fuLow() ? FU.white : ready ? FU.text : FU.dim; }

// Tank bar: share of the tank that's full.
function fuTankW(full) {
    const max = fuCalc('MaxFuel');
    const f = max > 0 ? Math.min(Math.max(fuCalc('Fuel') / max, 0), 1) : 0;
    return Math.max(1, Math.round(full * f));
}
function fuTankColor() {
    if (fuLow()) return FU.white;
    return fuReady() && fuLapsLeft() < FU_WARN_LAPS ? FU.orange : FU.cyan;
}
function fuTankTrack() { return fuLow() ? FU.white20 : FU.track; }
function fuTankSize() { const m = fuCalc('MaxFuel'); return m > 0 ? m.toFixed(0) : ''; }

function fuFuelText() { return fuCalc('Fuel').toFixed(1); }
function fuPerLapText() { return fuReady() ? fuPerLap().toFixed(2) : '–'; }
function fuLastText() { const v = fuCalc('ConsumptionLastLap'); return fuReady() && v > 0 ? v.toFixed(2) : '–'; }
function fuLapsText() { return fuReady() ? fuLapsLeft().toFixed(1) : '–'; }

// Finish: laps of fuel spare (+) or short (-) at the finish.
function fuFinishLaps() { return fuCalc('ExtraFuelAtFinish') / fuPerLap(); }
function fuFinishText() { return fuReady() ? fuSigned(fuFinishLaps(), 1) : '–'; }
function fuFinishColor() {
    if (fuLow()) return FU.white;
    if (!fuReady()) return FU.dim;
    return fuFinishLaps() >= 0 ? FU.green : FU.red;
}

// Fifth cell: Finish in a race, Avg 5 everywhere else (there is no finish to measure against).
function fuCell5Label() { return fuInRace() ? 'Finish' : 'Avg 5'; }
function fuCell5Text() { return fuInRace() ? fuFinishText() : fuAvgText(); }
function fuCell5Color() { return fuInRace() ? fuFinishColor() : fuAvgColor(); }

// ---------- target (fuel saving) ----------

// Per-lap use that gets you to the finish on what's in the tank; 0 when saving can't get you there.
function fuTarget() {
    if (!fuRaceSession() || !fuStopNeeded()) return 0;
    const togo = fuLapsToGo();
    if (togo <= 0) return 0;
    const t = fuCalc('Fuel') / togo;
    const saving = 1 - t / fuPerLap();
    return saving > 0 && saving <= FU_SAVE_MAX ? t : 0;
}
function fuTargetText() { const t = fuTarget(); return t > 0 ? t.toFixed(2) : '–'; }
function fuTargetColor() { return fuTarget() > 0 ? FU.text : FU.dim; }

// Last and Avg 5: green when they meet the target, orange when not (only while Target shows).
function fuVsTarget(v) {
    const t = fuTarget();
    if (fuLow()) return FU.white;
    if (!fuReady() || v <= 0) return FU.dim;
    if (t <= 0) return FU.text;
    return v <= t ? FU.green : FU.orange;
}
function fuLastColor() { return fuVsTarget(fuCalc('ConsumptionLastLap')); }
function fuAvgText() { const v = fuCalc('Tracker.RecentConsumption'); return v > 0 ? v.toFixed(2) : '–'; }
function fuAvgColor() { return fuVsTarget(fuCalc('Tracker.RecentConsumption')); }

// ---------- row 2: what to add ----------

// Est: litres to add to reach the finish; "–" when no stop is needed (row 2 is always visible).
function fuEstText() { return fuStopNeeded() ? fuCalc('RefuelNeeded').toFixed(1) : '–'; }
function fuEstColor() { return fuStopNeeded() ? FU.text : FU.dim; }

function fuAuto() { return fuBool(FU_TEL + 'dpFuelAutoFillEnabled') || fuBool(FU_TEL + 'dpFuelAutoFillActive'); }
function fuFillOn() { return (fuNum(fuTel('PitSvFlags')) & 0x10) !== 0 || fuAuto(); }
// iRacing reports the pit-menu amount in litres; match the fuel calculator's units.
function fuGallons() { return String(isnull($prop('benofficial2.FuelCalc.Units'), 'L')).toLowerCase().indexOf('gal') === 0; }
function fuSet() { const l = fuNum(fuTel('PitSvFuel')); return fuGallons() ? l / 3.78541 : l; }
function fuSetLabel() { return fuAuto() ? 'Auto' : 'Set'; }
function fuSetLabelColor() { return fuAuto() ? FU.ink : FU.label; }
function fuSetText() { return fuFillOn() ? fuSet().toFixed(1) : 'Off'; }
function fuSetColor() {
    if (!fuFillOn()) return FU.dim;
    return fuSet() + 0.05 >= fuCalc('RefuelNeeded') ? FU.green : FU.orange;
}

function fuStopsText() { return fuCalc('PitStopsNeeded').toFixed(0); }

// ---------- race estimate (practice and the menu) ----------

// The event's next race: the first race session from the current one on. Null when there isn't one (lone practice).
function fuRace() {
    const now = fuNum(fuTel('SessionNum'));
    let race = null;
    for (let i = 0; i <= 8; i++) {
        const s = FU_SES + 'SessionInfo.Sessions' + format(i, '00');
        const num = $prop(s + '.SessionNum');
        if (num == null || fuNum(num) < now || String($prop(s + '.SessionType')).indexOf('Race') < 0) continue;
        if (race == null || fuNum(num) < race.num) {
            race = { num: fuNum(num), laps: fuNum($prop(s + '.SessionLaps')), secs: fuNum($prop(s + '.SessionTime')) };
        }
    }
    return race;
}
function fuHasRace() { return fuRace() != null; }

// TimeSpan ("00:01:32.4") or number, to seconds.
function fuSecs(v) {
    if (v == null) return 0;
    if (typeof v === 'number') return v;
    return String(v).split(':').reduce((t, p) => t * 60 + parseFloat(p), 0) || 0;
}
// Lap time the estimates use: the class best, or iRacing's estimate until a lap is set.
function fuLapSecs() { return fuSecs($prop('benofficial2.FuelCalc.BestLapTime')); }
function fuLapText() {
    const t = Math.round(fuLapSecs() * 10) / 10, m = Math.floor(t / 60), s = t - m * 60;
    return t > 0 ? m + ':' + (s < 10 ? '0' : '') + s.toFixed(1) : '';
}
function fuLapsIn(secs) { const lap = fuLapSecs(); return lap > 0 && secs > 0 ? Math.ceil(secs / lap) : 0; }

// A timed race runs as many laps as fit in its time; a lap race runs its laps unless the time runs out first.
function fuRaceTimed() {
    const r = fuRace();
    if (r == null) return false;
    const fit = fuLapsIn(r.secs);
    return fit > 0 && (r.laps <= 0 || fit < r.laps);
}
function fuRaceLaps() {
    const r = fuRace();
    if (r == null) return 0;
    return fuRaceTimed() ? fuLapsIn(r.secs) : Math.max(0, r.laps);
}

// Display units per litre (the fuel calculator may be in gallons, kg or lb).
function fuPerLitre() {
    const l = fuNum($prop(FU_SES + 'DriverInfo.DriverCarFuelMaxLtr'));
    return l > 0 && fuCalc('MaxFuel') > 0 ? fuCalc('MaxFuel') / l : 1;
}
// Fuel to race this many laps: a formation lap, plus the fuel calculator's own margins
// (extra consumption, extra laps, reserve) so it lines up with Est once the race is on.
function fuNeed(laps) {
    if (!fuReady() || laps <= 0) return 0;
    const oval = fuBool('benofficial2.Session.Oval');
    const formation = fuBool('benofficial2.Session.StandingStart') ? 0 : oval ? 2 : 1;
    const perLap = fuPerLap() * (1 + fuCalc('ExtraConsumptionPct') / 100);
    return perLap * (laps + formation + fuCalc(oval ? 'ExtraLapsOval' : 'ExtraLaps'))
        + fuCalc('FuelReserveLiters') * fuPerLitre();
}
function fuTank() { return fuCalc('MaxFuelAllowed') > 0 ? fuCalc('MaxFuelAllowed') : fuCalc('MaxFuel'); }
function fuStopsFor(need) { const t = fuTank(); return need > 0 && t > 0 ? Math.max(0, Math.ceil(need / t) - 1) : 0; }

function fuRaceNeed() { return fuNeed(fuRaceLaps()); }
function fuRaceLapsText() { const l = fuRaceLaps(); return l > 0 ? (fuRaceTimed() ? '~' : '') + l : '–'; }
function fuRaceNeedText() { const n = fuRaceNeed(); return n > 0 ? n.toFixed(1) : '–'; }
function fuRaceStopsText() { const n = fuRaceNeed(); return n > 0 ? fuStopsFor(n).toFixed(0) : '–'; }
function fuDashDim(text) { return text === '–' ? FU.dim : FU.text; }

// Setup: the fuel in the current setup. Green when it covers the race (or fills the tank when the race takes a stop).
function fuSetupText() { const v = fuCalc('SetupFuelLevel'); return v > 0 ? v.toFixed(1) : '–'; }
function fuSetupColor() {
    const v = fuCalc('SetupFuelLevel'), n = fuRaceNeed(), t = fuTank();
    if (v <= 0) return FU.dim;
    if (n <= 0) return FU.text;
    return v + 0.05 >= (t > 0 ? Math.min(n, t) : n) ? FU.green : FU.orange;
}

// Line under the cells: what the estimate is based on.
function fuNote() {
    const r = fuRace(), lap = fuLapText();
    let s = 'Fuel for race length';
    if (r != null) s = fuRaceTimed() ? Math.round(r.secs / 60) + ' min' : r.laps > 0 ? r.laps + ' laps' : 'Race';
    if (lap !== '' && (r == null || fuRaceTimed())) s += ' · lap ' + lap;
    return fuReady() ? s : s + ' · no laps yet';
}

// No race in the event: the fuel for each of FU_LENGTHS. Orange when it's more than a tank.
function fuLenLabel(i) { return FU_LENGTHS[i] + ' m'; }
function fuLenNeed(i) { return fuNeed(fuLapsIn(FU_LENGTHS[i] * 60)); }
function fuLenText(i) { const n = fuLenNeed(i); return n > 0 ? n.toFixed(1) : '–'; }
function fuLenColor(i) {
    const n = fuLenNeed(i);
    if (n <= 0) return FU.dim;
    return fuTank() > 0 && n > fuTank() ? FU.orange : FU.text;
}

// ---------- tyres (column on the right) ----------
// iRacing only updates wear in the pit box, so this is the tread left as read at the last stop.
// c = 'LF', 'RF', 'LR' or 'RR'.
const FU_TYRE_BIT = { LF: 0x01, RF: 0x02, LR: 0x04, RR: 0x08 };

function fuTyreWear(c) {
    const parts = ['L', 'M', 'R'].map(z => $prop(FU_TEL + c + 'wear' + z));
    if (parts.some(v => v == null)) return -1;
    const avg = parts.reduce((a, v) => a + fuNum(v), 0) / 3;
    return avg <= 1.0001 ? avg * 100 : avg;   // reported as 0-1
}
function fuTyreText(c) { const w = fuTyreWear(c); return w < 0 ? '–' : Math.round(w).toString(); }
function fuTyreChange(c) { return (fuNum(fuTel('PitSvFlags')) & FU_TYRE_BIT[c]) !== 0; }
function fuTyreBg(c) { return fuTyreChange(c) ? '#D93DDC84' : '#388FA4BF'; }
function fuTyreFg(c) { return fuTyreChange(c) ? FU.ink : FU.text; }

// Compound ticked for the next stop, by iRacing's own name ("Hard", "Wet", ...). Falls back to the current one.
function fuCompound() {
    const idx = fuNum(fuTel('PitSvTireCompound'));
    const name = $prop('DataCorePlugin.GameRawData.SessionData.DriverInfo.DriverTires' + format(idx + 1, '00') + '.TireCompoundType');
    const s = String(isnull(name, isnull($prop('benofficial2.Player.TireCompound'), ''))).trim();
    return s;
}
function fuCompoundColor() { return fuCompound().toLowerCase().indexOf('wet') === 0 ? '#FF4DB2FF' : FU.text; }

// Sets left, only in races with a tyre limit (iRacing reports 255 for unlimited).
function fuSetsText() {
    const n = fuNum(fuTel('TireSetsAvailable'));
    if (fuTel('TireSetsAvailable') == null || n >= 255 || n < 0) return '';
    return n + (n === 1 ? ' set' : ' sets');
}

// ---------- pit window bar ----------

function fuWinOpen() { return fuCalc('PitWindowLap'); }
function fuWinClose() { return fuCalc('PitLap'); }
function fuWinIsOpen() { return fuBool('benofficial2.FuelCalc.PitWindowIndicatorOn'); }
function fuWinOpenText() { const l = fuWinOpen(); return l > 0 ? 'L' + l.toFixed(0) : ''; }
function fuWinCloseText() { const l = fuWinClose(); return l > 0 ? 'L' + l.toFixed(0) : ''; }
function fuWinOpenColor() { return fuWinIsOpen() ? FU.green : FU.label; }

function fuFrac(lap) {
    const total = fuCalc('EstimatedTotalLaps');
    return total > 0 ? Math.min(Math.max(lap / total, 0), 1) : 0;
}
function fuWinLeft(x0, w) { return x0 + Math.round(w * fuFrac(fuWinOpen())); }
function fuWinW(w) {
    const a = Math.round(w * fuFrac(fuWinOpen()));
    const b = Math.round(w * fuFrac(Math.max(fuWinClose(), fuWinOpen())));
    return Math.max(2, b - a);
}
function fuWinColor() { return fuWinIsOpen() ? FU.green : FU.win; }
function fuNowLeft(x0, w) { return x0 + Math.round(w * fuFrac(fuLapsDone())) - 1; }
