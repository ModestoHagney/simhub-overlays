// Niftyfi.sh Rejoin: a traffic pop-up for rejoining the track and leaving the pits, plus a pit speed guide.
// Rejoin uses benofficial2's rejoin helper; pit exit uses the relative's cars behind you, ignoring cars in the pits.
// Every function takes `root` (per-binding state); only numbers and strings are stored on it.

// Gaps in seconds. Rejoin matches benofficial2's rejoin helper settings (clear / care); pit exit warns earlier.
const NR_GAPS = { rejoin: [3.5, 1.5], pit: [5.0, 2.5] };
const NR_SCAN = 8;          // relative rows to look through for cars on track
const NR_HOLD_MS = 1500;    // green "clear" after the pop-up's reason goes away
const NP_HOLD_MS = 1000;    // green "limiter on" before the pit speed guide hides
const NP_RANGE = [20, 60];  // pit speed bar: from 20 under the limit to 60 over

const NR_TEL = 'DataCorePlugin.GameRawData.Telemetry.';
const NR_SESSION = 'DataCorePlugin.GameRawData.SessionData.';
const NR = {
    green: '#D93DDC84', orange: '#D9FF8C00', yellow: '#D9FFE04C', red: '#D9CC3333',
    ink: '#FF15181C', inkSub: '#B815181C', inkDiv: '#4015181C', inkBar: '#5915181C', inkTrack: '#2E15181C', inkFill: '#8C15181C',
    white: '#FFFFFFFF', whiteSub: '#BFFFFFFF', whiteDiv: '#40FFFFFF', whiteBar: '#73FFFFFF', whiteTrack: '#33FFFFFF', whiteFill: '#B3FFFFFF',
    tabText: '#FFE6E8EB', clear: '#00000000',
};

function nrBool(p) { return isnull($prop(p), false) == true; }
function nrNum(v) { const n = parseFloat(v); return isFinite(n) ? n : 0; }
function nrTel(v) { return $prop(NR_TEL + v); }
function nrNow() { return new Date().getTime(); }

// ---------- session ----------

function nrRunning() {
    return nrBool('benofficial2.iRacingRunning') && !nrBool('benofficial2.Session.SessionScreen')
        && !nrBool(NR_TEL + 'IsReplayPlaying') && nrNum(nrTel('PlayerCarTowTime')) <= 0
        && !nrUiHidden();
}

// iRacing's UI hidden (camera state bit 8). SimHub may pass it as a number or as the flag names.
function nrUiHidden() {
    const v = nrTel('CamCameraState');
    return (nrNum(v) & 8) != 0 || String(v).indexOf('UIHidden') >= 0;
}

// Races only count once the green flag is out and there's no caution (grid, pace laps, safety car).
function nrGreen() {
    if (!nrBool('benofficial2.Session.Race')) return true;
    const flags = nrNum(nrTel('SessionFlags'));
    return nrNum(nrTel('SessionState')) === 4 && (flags & (0x4000 | 0x8000)) === 0;
}

function nrMulticlass() { return nrNum($prop('benofficial2.Standings.Class01.DriverCount')) > 0; }

function nrOnPitRoad() { return nrBool(NR_TEL + 'OnPitRoad') || nrBool('benofficial2.Player.InPit'); }
function nrInStall() { return nrBool(NR_TEL + 'PlayerCarInPitStall'); }
// iRacing track surface 2 = in the pit entry lane, before pit road proper.
function nrPitEntry() { return nrNum(nrTel('PlayerTrackSurface')) === 2 && !nrOnPitRoad(); }

// On pit road, out of your box, and past it (so driving in doesn't count).
function nrLeavingPits() {
    if (!nrOnPitRoad() || nrInStall()) return false;
    const box = $prop(NR_SESSION + 'DriverInfo.DriverPitTrkPct');
    if (box == null) return true;
    const d = ((nrNum(nrTel('LapDistPct')) - nrNum(box)) % 1 + 1) % 1;
    return d < 0.5;
}

// ---------- traffic pop-up ----------

// 'rejoin', 'pit' or '' right now.
function nrMode() {
    if (!nrRunning() || nrBool('benofficial2.Session.LoneQual')) return '';
    if (nrLeavingPits()) return 'pit';
    if (!nrOnPitRoad() && !nrPitEntry() && nrGreen() && nrBool('benofficial2.RejoinHelper.Visible')) return 'rejoin';
    return '';
}

// Like nrMode, but keeps the last mode for NR_HOLD_MS after it ends (shown as a green "clear").
function nrShown(root) {
    const m = nrMode();
    const now = nrNow();
    if (m !== '') { root.hm = m; root.ht = now; return m; }
    return root.hm && now - root.ht < NR_HOLD_MS ? root.hm : '';
}

// Setup mode: show both parts all the time (even outside a session) to size and position the overlay in SimHub.
const NR_SETUP = false;

function nrVisible(root) { return NR_SETUP || nrShown(root) !== ''; }
function nrLabel(root) { return nrShown(root) === 'pit' ? 'PIT EXIT' : 'REJOIN'; }

function nrRel(i, f) { return $prop('benofficial2.Relative.Behind' + format(i, '00') + '.' + f); }
function nrOnTrack(i) { return isnull(nrRel(i, 'RowVisible'), false) == true && isnull(nrRel(i, 'InPit'), false) != true; }
function nrRelGap(i) { return Math.abs(nrNum(nrRel(i, 'GapToPlayer'))); }

// Row of the nearest car behind that's on track, or -1.
function nrCarRow() {
    for (let i = 0; i < NR_SCAN; i++) if (nrOnTrack(i)) return i;
    return -1;
}

// Seconds until the approaching car arrives; 0 = nobody coming (or holding).
function nrGap() {
    const m = nrMode();
    if (m === 'rejoin') return Math.max(0, nrNum($prop('benofficial2.RejoinHelper.Gap')));
    if (m === 'pit') { const i = nrCarRow(); return i < 0 ? 0 : nrRelGap(i); }
    return 0;
}

function nrLimits() { return NR_GAPS[nrMode() === 'pit' ? 'pit' : 'rejoin']; }

// 0 = clear, 1 = care, 2 = wait.
function nrState() {
    const g = nrGap();
    const lim = nrLimits();
    if (g <= 0 || g >= lim[0]) return 0;
    return g >= lim[1] ? 1 : 2;
}

function nrStateText() { return ['CLEAR', 'CARE', 'WAIT'][nrState()]; }
function nrGapText() { const g = nrGap(); return g > 0 ? g.toFixed(1) : ''; }
function nrUnitVisible() { return nrGap() > 0; }

function nrCarText() {
    const i = nrCarRow();
    if (i < 0 || nrGap() <= 0) return '';
    const n = String(isnull(nrRel(i, 'Number'), '')).replace('#', '').trim();
    return n === '' ? '' : '#' + n;
}
function nrPlainCarText() { return nrMulticlass() ? '' : nrCarText(); }
function nrTabVisible() { return nrMulticlass() && nrCarText() !== ''; }
function nrTabText() { return nrTabVisible() ? nrCarText() : ''; }
function nrClassColor() { const i = nrCarRow(); return i < 0 ? NR.clear : isnull(nrRel(i, 'CarClassColor'), NR.clear); }

// Other cars on track inside the clear gap, after the first one.
function nrMoreText() {
    const first = nrCarRow();
    if (first < 0 || nrGap() <= 0) return '';
    const clear = nrLimits()[0];
    let n = 0;
    for (let i = first + 1; i < NR_SCAN; i++) if (nrOnTrack(i) && nrRelGap(i) < clear) n++;
    return n > 0 ? '+' + n : '';
}

function nrBg() { return [NR.green, NR.orange, NR.red][nrState()]; }
function nrOnRed() { return nrState() === 2; }
function nrFg() { return nrOnRed() ? NR.white : NR.ink; }
function nrSub() { return nrOnRed() ? NR.whiteSub : NR.inkSub; }
function nrDiv() { return nrOnRed() ? NR.whiteDiv : NR.inkDiv; }
function nrBar() { return nrOnRed() ? NR.whiteBar : NR.inkBar; }

// Bar only in CARE and WAIT; it shrinks from full at the clear gap to nothing as the car arrives.
function nrBarVisible() { return nrState() > 0; }
function nrBarW(full) { return Math.max(1, Math.round(full * Math.min(nrGap() / nrLimits()[0], 1))); }

// ---------- pit speed guide ----------

function npMetric() { return nrNum(nrTel('DisplayUnits')) === 1; }

// Pit speed limit in the display units ("72.42 kph" / "45.00 mph" in the session info).
function npLimit() {
    const raw = String(isnull($prop(NR_SESSION + 'WeekendInfo.TrackPitSpeedLimit'), ''));
    let kph = nrNum(raw);
    if (raw.indexOf('mph') >= 0) kph *= 1.609344;
    return npMetric() ? kph : kph / 1.609344;
}

function npSpeed() { const ms = nrNum(nrTel('Speed')); return npMetric() ? ms * 3.6 : ms * 2.236936; }
function npLimiterOn() { return (nrNum(nrTel('EngineWarnings')) & 0x10) !== 0; }
function npInZone() { return nrRunning() && (nrOnPitRoad() || nrPitEntry()) && !nrInStall() && npLimit() > 0; }
function npDelta() { return Math.round(npSpeed() - npLimit()); }

// 3 = red (more than 5 over), 2 = orange (over), 1 = yellow (under, limiter off), 0 = green (under, limiter on).
function npState() {
    const d = npDelta();
    if (d > 5) return 3;
    if (d > 0) return 2;
    return npLimiterOn() ? 0 : 1;
}

// Shown in the zone until it's been green for NP_HOLD_MS.
function npVisible(root) {
    if (NR_SETUP) return true;
    if (!npInZone()) { root.pg = 0; return false; }
    const now = nrNow();
    if (npState() !== 0) { root.pg = now; return true; }
    return root.pg > 0 && now - root.pg < NP_HOLD_MS;
}

function npLabel() { return nrPitEntry() ? 'PIT ENTRY' : 'PIT LANE'; }
function npDeltaText() { const d = npDelta(); return d > 0 ? '+' + d : d < 0 ? '−' + (-d) : '0'; }
function npLimiterText() { return npLimiterOn() ? 'ON' : 'OFF'; }

function npBg() { return [NR.green, NR.yellow, NR.orange, NR.red][npState()]; }
function npOnRed() { return npState() === 3; }
function npFg() { return npOnRed() ? NR.white : NR.ink; }
function npSub() { return npOnRed() ? NR.whiteSub : NR.inkSub; }
function npDiv() { return npOnRed() ? NR.whiteDiv : NR.inkDiv; }
function npTrack() { return npOnRed() ? NR.whiteTrack : NR.inkTrack; }
function npFill() { return npOnRed() ? NR.whiteFill : NR.inkFill; }

// Speed bar from limit - 20 to limit + 60; the limit tick sits at 25%.
function npFillW(full) {
    const f = (npSpeed() - npLimit() + NP_RANGE[0]) / (NP_RANGE[0] + NP_RANGE[1]);
    return Math.max(1, Math.round(full * Math.min(Math.max(f, 0), 1)));
}
