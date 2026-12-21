// Niftyfi.sh Relative - shared helpers.
// Slots: 'L' = class leader, -3..-1 = ahead (closest is -1), 0 = you, 1..3 = behind.
// `root` is per-binding state in SimHub, so every cache below is per binding.

const NF = {
    text: '#FFE6E8EB', sub: '#FFD5D9DE', muted: '#FF7C8591', pos: '#FF9AA3AD',
    green: '#FF3DDC84', red: '#FFFF6B5E', blue: '#FF4DB2FF', purple: '#FFC77DFF',
    amber: '#FFF5B83D', white: '#FFFFFFFF', dark: '#FF15181C',
    chip: '#D90F1318', alert: '#D9CC3333', clear: '#00000000',
    tabOther: '#FF3A424D', tabMe: '#FF8FA4BF', adjusted: '#38F5B83D', wheel: '#FF8FA4BF', blockLabel: '#FF8A939E',
    absOn: '#FFFFE04C', trackFaint: '#408FA4BF', trackHot: '#59F5B83D'
};
const NF_ROWS = 25;
const NF_LIC = { A: '2F9BFF', B: '3DDC84', C: 'F5D547', D: 'FF9F1C', R: 'FF5A4E', P: 'B066FF' };
const NF_STD_FIELD = { InPit: 'InPitLane', GapToPlayer: 'DeltaToPlayer' };
const NF_TEL = 'DataCorePlugin.GameRawData.Telemetry.';
const NF_MINUS = '−';  // true minus: same width and height as '+' in Chakra Petch (a hyphen is narrower)
// Pixel sizes come from NiftyfishLayout.js, which the layout script writes alongside the dashboard.
function nfL() {
    return typeof NF_LAYOUT !== 'undefined' ? NF_LAYOUT
        : { flagW: 50, corner: [14, 12.6, 11.2], incLabW: 17, incCharW: 9.2, incPad: 25, incLapW: 70, secX: 511, secW: 140,
            secGap: 2, chipsX: 142, chipsW: 373, chipGap: 2, chipMax: 51, chipShort: 38, chipLong: 42,
            topBig: 60, topTest: 145, bottom: 393 };
}
const NF_FLAG_MS = 250;
const NF_FLAG_BASE = {
    chk: '#FFF4F4F4', black: '#FF0B0B0B', meat: '#FF0B0B0B', debris: '#FFFFD60A',
    yellow: '#FFFFD60A', blue: '#FF1E6FFF', white: '#FFF4F4F4', green: '#FF1FBF4A'
};

function nfNow() { return new Date().getTime(); }
function nfBool(p) { return isnull($prop(p), false) == true; }
function nfTel(v) { return $prop(NF_TEL + v); }

// ---------- session ----------

// Setup mode: show the overlay all the time (even outside a session) to size and position it in SimHub.
const NF_SETUP = false;

// iRacing's UI hidden (camera state bit 8): hide the overlay with it.
function nfUiHidden() { return (Number(nfTel('CamCameraState')) & 8) != 0; }

// Takes root so sector timing keeps running while the overlay is hidden (garage, menus, UI off).
function nfShow(root) {
    if (root) nfSecUpdate(root);
    if (NF_SETUP) return true;
    return nfBool('benofficial2.iRacingRunning') && !nfBool('benofficial2.Session.SessionScreen') && !nfUiHidden();
}
function nfIsRace() { return nfBool('benofficial2.Session.Race'); }
function nfIsLoneQual() { return nfBool('benofficial2.Session.LoneQual'); }
function nfSessionType() { return String(isnull($prop('DataCorePlugin.GameData.SessionTypeName'), '')).toLowerCase(); }
// Test drive: iRacing's event type is "Test" and the session is "Offline Testing".
function nfIsTest() {
    return String(isnull($prop('DataCorePlugin.GameRawData.SessionData.WeekendInfo.EventType'), '')).toLowerCase() === 'test'
        || nfSessionType().indexOf('testing') >= 0;
}
function nfIsPractice() { return !nfIsTest() && nfSessionType().indexOf('practice') >= 0; }
// Which middle and top bar to show: 'test' (your laps), 'lone' (lone quali board), 'race', 'other' (practice, open quali).
function nfMode() { return nfIsTest() ? 'test' : nfIsLoneQual() ? 'lone' : nfIsRace() ? 'race' : 'other'; }
function nfModeIs(m) { return nfMode() === m; }
// The panel is shorter in test drive (5 lap rows) and sits on the bottom edge.
function nfPanelTop() { const L = nfL(); return nfIsTest() ? L.topTest : L.topBig; }
function nfPanelH() { return nfL().bottom - nfPanelTop(); }
// Relative rows only carry last laps, so best laps are shown only in lone qualifying (standings rows).
function nfShowBest() { return nfIsLoneQual(); }
function nfIsMulticlass() { return Number(isnull($prop('benofficial2.Standings.Class01.DriverCount'), 0)) > 0; }

// ---------- formatting ----------

function nfSecs(v) {
    if (v == null || v === '') return 0;
    if (typeof v === 'number') return v;
    let s = String(v).trim();
    let sign = 1;
    if (s.charAt(0) === '-' || s.charAt(0) === NF_MINUS) { sign = -1; s = s.substring(1); }
    const parts = s.split(':');
    let t = 0;
    for (let i = 0; i < parts.length; i++) t = t * 60 + parseFloat(parts[i]);
    return isNaN(t) ? 0 : sign * t;
}

function nfLap(v, empty) {
    const t = Math.round(nfSecs(v) * 100) / 100;
    if (t <= 0) return empty == null ? '' : empty;
    const m = Math.floor(t / 60);
    const s = t - m * 60;
    return m + ':' + (s < 10 ? '0' : '') + s.toFixed(2);
}

function nfClock(secs) {
    if (secs <= 0 || secs > 172800) return '--';
    secs = Math.floor(secs);
    const h = Math.floor(secs / 3600);
    const m = Math.floor((secs % 3600) / 60);
    const s = secs % 60;
    const pad = n => (n < 10 ? '0' : '') + n;
    return h > 0 ? h + ':' + pad(m) + ':' + pad(s) : m + ':' + pad(s);
}

function nfNum(v) {
    if (typeof v === 'number') return v;
    const n = Number(v);
    return isNaN(n) ? nfSecs(v) : n;
}

// ---------- standings lookups ----------

function nfClassIdx() { return format(isnull($prop('benofficial2.Standings.PlayerCarClassIdx'), 0), '00'); }
function nfClassProp(f) { return $prop('benofficial2.Standings.Class' + nfClassIdx() + '.' + f); }

function nfStd(cls, row, f) {
    return $prop('benofficial2.Standings.Class' + cls + '.Row' + format(row, '00') + '.' + f);
}

function nfPlayerStdRow(root) {
    const now = nfNow();
    if (root.psr != null && now - root.psrT < 1000) return root.psr;
    const cls = nfClassIdx();
    let r = -1;
    for (let i = 0; i < NF_ROWS; i++) {
        if (isnull(nfStd(cls, i, 'IsPlayer'), false) == true) { r = i; break; }
    }
    root.psr = r;
    root.psrT = now;
    return r;
}

function nfCarNum(v) { return String(isnull(v, '')).replace('#', '').trim(); }

// Finds a car's standings row by car number. Only plain numbers are kept on `root` (where the car
// was last found); that spot is checked first and the standings are rescanned only if it moved.
function nfStdByNumber(root, num) {
    const n = nfCarNum(num);
    if (n === '') return null;
    if (root.hc != null && root.hc >= 0) {
        const cls = format(root.hc, '00');
        if (nfCarNum(nfStd(cls, root.hr, 'Number')) === n) return [cls, root.hr];
    }
    const now = nfNow();
    if (root.missN === n && now - root.missT < 1000) return null;
    for (let c = 0; c < 4; c++) {
        const cls = format(c, '00');
        for (let i = 0; i < NF_ROWS; i++) {
            if (nfCarNum(nfStd(cls, i, 'Number')) === n) { root.hc = c; root.hr = i; return [cls, i]; }
        }
    }
    root.hc = -1;
    root.missN = n;
    root.missT = now;
    return null;
}

// ---------- slot data ----------

function nfGet(root, slot, f) {
    if (slot === 'L') return nfStd(nfClassIdx(), 0, NF_STD_FIELD[f] || f);
    if (nfIsLoneQual()) {
        const pr = nfPlayerStdRow(root);
        const row = pr + slot;
        if (pr < 0 || row < 0 || row >= NF_ROWS) return null;
        return nfStd(nfClassIdx(), row, NF_STD_FIELD[f] || f);
    }
    if (slot == 0) {
        const who = isnull($prop('benofficial2.Highlighted.CarIdx'), -1) >= 0 ? 'Highlighted' : 'Player';
        return $prop('benofficial2.' + who + '.' + (f === 'iRating' ? 'IRating' : f));
    }
    if (slot < 0) return $prop('benofficial2.Relative.Ahead' + format(-slot - 1, '00') + '.' + f);
    return $prop('benofficial2.Relative.Behind' + format(slot - 1, '00') + '.' + f);
}

function nfRowVisible(root, slot) {
    if (slot === 'L') {
        const cls = nfClassIdx();
        return isnull(nfStd(cls, 0, 'RowVisible'), false) == true
            && isnull(nfStd(cls, 0, 'IsPlayer'), false) != true;
    }
    if (nfIsLoneQual()) {
        const pr = nfPlayerStdRow(root);
        const row = pr + slot;
        return pr >= 0 && row >= 0 && row < NF_ROWS
            && isnull(nfStd(nfClassIdx(), row, 'RowVisible'), false) == true;
    }
    if (slot == 0) return true;
    return isnull(nfGet(root, slot, 'RowVisible'), false) == true;
}

// 1 = a lap or more ahead of you (red), -1 = a lap or more down (blue), 0 = same lap.
function nfLapState(root, slot) {
    if (slot === 'L' || slot == 0 || !nfIsRace() || nfIsLoneQual()) return 0;
    const lap = Number(isnull(nfGet(root, slot, 'CurrentLapHighPrecision'), 0));
    const me = Number(isnull(nfGet(root, 0, 'CurrentLapHighPrecision'), 0));
    if (lap <= 0 || me <= 0) return 0;
    const d = lap - me;
    return d > 0.5 ? 1 : d < -0.5 ? -1 : 0;
}

function nfInPit(root, slot) { return isnull(nfGet(root, slot, 'InPit'), false) == true; }

// ---------- row cells ----------

function nfTabBg(root, slot) {
    if (nfIsMulticlass()) return isnull(nfGet(root, slot, 'CarClassColor'), NF.tabOther);
    return slot == 0 ? NF.tabMe : NF.tabOther;
}

function nfTabFg(root, slot) { return nfIsMulticlass() || slot == 0 ? NF.dark : NF.text; }

function nfPos(root, slot) {
    const p = Number(isnull(nfGet(root, slot, 'LivePositionInClass'), 0));
    return p > 0 ? String(p) : '--';
}

// Returns null when the car can't be found in the standings.
function nfPosChange(root, slot) {
    let hit = null;
    if (slot === 'L') hit = [nfClassIdx(), 0];
    else if (slot == 0) { const pr = nfPlayerStdRow(root); if (pr >= 0) hit = [nfClassIdx(), pr]; }
    else hit = nfStdByNumber(root, nfGet(root, slot, 'Number'));
    return hit ? Number(isnull(nfStd(hit[0], hit[1], 'PositionChange'), 0)) : null;
}

// Blank when the car isn't in benofficial2's standings (outside its row limits) or hasn't moved.
function nfGainText(root, slot) {
    if (!nfIsRace()) return '';
    const g = nfPosChange(root, slot);
    if (g == null || g == 0) return '';
    return g > 0 ? '▲' + g : '▼' + (-g);
}

function nfGainColor(root, slot) {
    const g = nfPosChange(root, slot);
    return g == null || g == 0 ? NF.muted : g > 0 ? NF.green : NF.red;
}

function nfNumber(root, slot) {
    const n = nfCarNum(nfGet(root, slot, 'Number'));
    return n === '' ? '' : '#' + n;
}

function nfNumberColor(root, slot) {
    const s = nfLapState(root, slot);
    return s > 0 ? NF.red : s < 0 ? NF.blue : NF.muted;
}

function nfName(root, slot) {
    const n = String(isnull(nfGet(root, slot, 'Name'), ''));
    return n.length > 22 ? n.substring(0, 21) + '…' : n;
}

function nfNameColor(root, slot) {
    if (slot == 0) return NF.white;
    const s = nfLapState(root, slot);
    if (s > 0) return NF.red;
    if (s < 0) return NF.blue;
    return nfInPit(root, slot) ? NF.muted : NF.sub;
}

function nfStatus(root, slot) {
    if (nfInPit(root, slot)) return 'PIT';
    if (isnull(nfGet(root, slot, 'Towing'), false) == true) return 'TOW';
    if (isnull(nfGet(root, slot, 'OutLap'), false) == true) return 'OUT';
    return '';
}

function nfStatusColor(root, slot) {
    const s = nfStatus(root, slot);
    return s === 'PIT' ? NF.amber : s === 'TOW' ? NF.red : NF.green;
}

// Looks up who is transmitting only when the talker changes.
function nfTalking(root, slot) {
    const idx = Number(isnull(nfTel('RadioTransmitCarIdx'), -1));
    if (idx < 0) return false;
    if (root.tIdx !== idx) {
        root.tIdx = idx;
        root.tNum = null;
        for (let i = 0; i < 64; i++) {
            const d = 'DataCorePlugin.GameRawData.SessionData.DriverInfo.Drivers' + format(i, '00');
            if ($prop(d + '.CarIdx') == idx) { root.tNum = nfCarNum($prop(d + '.CarNumber')); break; }
        }
    }
    return root.tNum != null && root.tNum !== '' && nfCarNum(nfGet(root, slot, 'Number')) === root.tNum;
}

function nfLicKey(root, slot) { return String(isnull(nfGet(root, slot, 'License'), 'R')).charAt(0).toUpperCase(); }

function nfLicText(root, slot) {
    const sr = Number(isnull(nfGet(root, slot, 'SafetyRating'), 0));
    return nfLicKey(root, slot) + ' ' + (sr > 0.01 ? (Math.floor(sr * 10) / 10).toFixed(1) : '--');
}

function nfLicColor(root, slot) { return '#FF' + (NF_LIC[nfLicKey(root, slot)] || '9AA3AD'); }
function nfLicBg(root, slot) { return '#33' + (NF_LIC[nfLicKey(root, slot)] || '9AA3AD'); }

function nfIRating(root, slot) {
    const ir = Number(isnull(nfGet(root, slot, 'iRating'), 0));
    return ir > 10 ? (Math.floor(ir / 100) / 10).toFixed(1) + 'k' : '--';
}

function nfIRChange(root, slot) {
    if (!nfIsRace()) return 0;
    return Math.round(Number(isnull(nfGet(root, slot, 'iRatingChange'), 0)));
}

function nfIRChangeText(root, slot) {
    if (!nfIsRace()) return '';
    const c = nfIRChange(root, slot);
    return c > 0 ? '+' + c : c < 0 ? String(c) : '0';
}

function nfIRChangeColor(root, slot) {
    const c = nfIRChange(root, slot);
    return c > 0 ? NF.green : c < 0 ? NF.red : NF.muted;
}

function nfTyre(root, slot) {
    const s = String(isnull(nfGet(root, slot, 'TireCompound'), ''));
    return s === '' ? '' : s.charAt(0).toUpperCase();
}

function nfTyreColor(root, slot) { return nfTyre(root, slot) === 'W' ? NF.blue : NF.red; }

function nfBestOf(root, slot) {
    if (slot === 'L' || slot == 0 || nfIsLoneQual()) return nfSecs(nfGet(root, slot, 'BestLapTime'));
    const hit = nfStdByNumber(root, nfGet(root, slot, 'Number'));
    return hit ? nfSecs(nfStd(hit[0], hit[1], 'BestLapTime')) : 0;
}

// Last lap everywhere except lone qualifying, where rows are standings rows and show best laps.
function nfLapValue(root, slot) {
    return nfShowBest() ? nfBestOf(root, slot) : nfSecs(nfGet(root, slot, 'LastLapTime'));
}

function nfLapText(root, slot) { return nfLap(nfLapValue(root, slot)); }

function nfClassBest() { return nfSecs(nfClassProp('BestLapTime')); }

function nfLapColor(root, slot) {
    const v = nfLapValue(root, slot);
    if (v <= 0) return NF.muted;
    const cb = nfClassBest();
    if (cb > 0 && Math.abs(v - cb) < 0.0005) return NF.purple;
    if (!nfShowBest()) {
        const pb = nfBestOf(root, slot);
        if (pb > 0 && Math.abs(v - pb) < 0.0005) return NF.green;
    }
    return slot == 0 ? NF.text : NF.pos;
}

function nfLeaderGap(root) {
    const pr = nfPlayerStdRow(root);
    if (pr < 0) return '';
    const cls = nfClassIdx();
    if (nfIsRace()) {
        const laps = Number(isnull(nfStd(cls, pr, 'LapsToClassLeader'), 0));
        if (laps >= 1) return NF_MINUS + laps + 'L';
        const g = Math.abs(nfNum(nfStd(cls, pr, 'GapToClassLeader')));
        return g > 0 ? NF_MINUS + g.toFixed(1) : '';
    }
    const lb = nfSecs(nfStd(cls, 0, 'BestLapTime'));
    const me = nfSecs(nfStd(cls, pr, 'BestLapTime'));
    return lb > 0 && me > 0 ? NF_MINUS + (me - lb).toFixed(2) : '';
}

// Practice: your own row's gap shows how far your best is from your optimal (best sectors added up).
function nfOptGap(root) {
    const o = nfOptimal(root), b = nfMyBest();
    return o > 0 && b > 0 ? '+' + Math.max(0, b - o).toFixed(2) : '';
}

function nfGapText(root, slot) {
    if (slot == 0) return nfIsPractice() ? nfOptGap(root) : '';
    if (slot === 'L') return nfLeaderGap(root);
    const g = nfNum(isnull(nfGet(root, slot, 'GapToPlayer'), 0));
    if (nfIsLoneQual()) return g == 0 ? '' : (g > 0 ? '+' : NF_MINUS) + Math.abs(g).toFixed(2);
    return Math.abs(g).toFixed(1);
}

// Green when the gap is moving in your favour, red when it isn't, sampled every 400ms.
function nfGapColor(root, slot) {
    if (slot == 0) return NF.purple;
    if (slot === 'L' || nfIsLoneQual()) return NF.text;
    const gap = Math.abs(nfNum(isnull(nfGet(root, slot, 'GapToPlayer'), 0)));
    const now = nfNow();
    const h = root.gh;
    if (h == null || gap == 0 || Math.abs(gap - h.g) > 1.0) {
        root.gh = { g: gap, t: now, c: NF.text };
        return NF.text;
    }
    if (now - h.t >= 400) {
        const d = gap - h.g;
        let c = NF.text;
        if (Math.abs(d) > 0.03) c = (slot < 0) === (d < 0) ? NF.green : NF.red;
        root.gh = { g: gap, t: now, c: c };
    }
    return root.gh.c;
}

// ---------- top bar ----------

function nfSof() {
    const s = Number(isnull(nfClassProp('Sof'), 0));
    return s > 0 ? (s / 1000).toFixed(1) + 'k' : '--';
}

function nfLapsTotal() { return Number(isnull($prop('benofficial2.Session.LapsTotal'), 0)); }
function nfIsLapRace() { return nfIsRace() && nfLapsTotal() > 0; }
function nfShowTimeLeft() { return !nfIsLapRace(); }

function nfTimeLeft() { return nfClock(nfSecs($prop('DataCorePlugin.GameData.SessionTimeLeft'))); }

function nfLapCounter() {
    const cur = Math.max(1, Number(isnull($prop('DataCorePlugin.GameData.CurrentLap'), 0)));
    if (nfIsLapRace()) return Math.min(cur, nfLapsTotal()) + ' / ' + nfLapsTotal();
    if (nfIsRace()) {
        const est = Math.round(Number(isnull(nfClassProp('EstimatedTotalLaps'), 0)));
        if (est > 0) return cur + ' / ~' + est;
    }
    return String(cur);
}

// Test drive top bar: laps done and time in the session.
function nfTestLaps() { return String(Math.max(0, Number(isnull($prop('DataCorePlugin.GameData.CompletedLaps'), 0)))); }
function nfTestTime() { return nfClock(Number(isnull(nfTel('SessionTime'), 0))); }

function nfPosText() {
    const p = Number(isnull($prop('benofficial2.Player.LivePositionInClass'), 0));
    const n = Number(isnull(nfClassProp('DriverCount'), 0));
    if (p <= 0) return '--';
    return n > 0 ? 'P' + p + ' / ' + n : 'P' + p;
}

function nfIncCount() { return Number(isnull($prop('benofficial2.Player.TeamIncidentCount'), 0)); }

function nfIncLimit() {
    const l = parseInt(String(isnull($prop('DataCorePlugin.GameRawData.SessionData.WeekendInfo.WeekendOptions.IncidentLimit'), '')), 10);
    return isNaN(l) ? 0 : l;
}

function nfIncText() {
    const l = nfIncLimit();
    return nfIncCount() + (l > 0 ? '/' + l : 'x');
}

// The Inc cell grows leftwards from `right` to fit its text (e.g. 123/250); Inc lap (test drive) sits left of it.
function nfIncCellW() { const L = nfL(); return Math.round(L.incLabW + nfIncText().length * L.incCharW + L.incPad); }
function nfIncCellLeft(right) { return right - nfIncCellW(); }
function nfIncLapLeft(right) { return nfIncCellLeft(right) - nfL().incLapW; }
// Left edge of whatever sits on the right of the top bar: the corner name stops there.
function nfHeadRightLeft(right) { return nfIsTest() ? nfIncLapLeft(right) : nfIncCellLeft(right); }

// Blends two '#AARRGGBB' colours; t = 0 gives a, t = 1 gives b.
function nfMix(a, b, t) {
    t = Math.max(0, Math.min(1, t));
    let out = '#';
    for (let i = 1; i < 9; i += 2) {
        const x = parseInt(a.substr(i, 2), 16);
        const y = parseInt(b.substr(i, 2), 16);
        const v = Math.round(x + (y - x) * t);
        out += (v < 16 ? '0' : '') + v.toString(16).toUpperCase();
    }
    return out;
}

const NF_INC_WARN_FROM = 0.75;
const NF_INC_ORANGE = '#FFFF8C00';
const NF_INC_RED = '#FFCC3333';

function nfIncFrac() { const l = nfIncLimit(); return l > 0 ? nfIncCount() / l : 0; }

// Orange up to 75% of the limit, blending to red at the limit; alpha is '#AA'.
function nfIncTone(alpha) {
    const f = nfIncFrac();
    const t = f < NF_INC_WARN_FROM ? 0 : (f - NF_INC_WARN_FROM) / (1 - NF_INC_WARN_FROM);
    return alpha + nfMix(NF_INC_ORANGE, NF_INC_RED, t).substring(3);
}

// Fills with the warning colour for 3s after a new incident.
function nfIncBg(root) {
    const c = nfIncCount();
    const now = nfNow();
    if (root.ic == null) root.ic = c;
    if (c > root.ic) root.it = now;
    root.ic = c;
    return root.it != null && now - root.it < 3000 ? nfIncTone('#D9') : NF.clear;
}

// Outline appears at 75% of the limit.
function nfIncOutline() { return nfIncFrac() >= NF_INC_WARN_FROM ? nfIncTone('#FF') : NF.clear; }

// ---------- corner names (data from Crew Chief, see NiftyfishCorners.js) ----------

function nfCornerList(root) {
    const track = String(isnull($prop('DataCorePlugin.GameRawData.SessionData.WeekendInfo.TrackName'), '')).toLowerCase();
    if (root.cTrack !== track) {
        root.cTrack = track;
        root.cList = [];
        const raw = typeof NF_CORNERS !== 'undefined' ? NF_CORNERS[track] : null;
        if (raw) {
            root.cList = raw.split('|').map(s => {
                const p = s.split(',');
                const name = p[2] || '';
                const turn = p[3] ? 'T' + p[3] : '';
                return { a: Number(p[0]), b: Number(p[1]), label: name ? (turn ? name + '  ' + turn : name) : 'Turn ' + p[3] };
            });
        }
    }
    return root.cList;
}

function nfCornerNow(root) {
    const list = nfCornerList(root);
    if (!list.length) return '';
    const d = Number(isnull(nfTel('LapDist'), -1));
    if (d < 0) return '';
    for (let i = 0; i < list.length; i++) {
        const c = list[i];
        if (c.a <= c.b ? (d >= c.a && d <= c.b) : (d >= c.a || d <= c.b)) return c.label;
    }
    return '';
}

// Fades in when you reach a corner and out when you leave it.
function nfCornerState(root) {
    const now = nfNow();
    const k = nfCornerNow(root);
    if (root.cTarget === undefined) { root.cTarget = k; root.cShown = k; root.cT = now - 1000; }
    if (k !== root.cTarget) { root.cTarget = k; root.cT = now; if (k !== '') root.cShown = k; }
    const p = Math.min(1, (now - root.cT) / 250);
    return { text: root.cShown || '', alpha: k === '' ? 1 - p : p };
}

function nfCornerText(root) {
    const t = nfCornerState(root).text.toUpperCase();
    return t.split(' ').map(w => w.split('').join(' ')).join(' ');
}

function nfCornerColor(root) {
    const a = Math.round(Math.max(0, Math.min(1, nfCornerState(root).alpha)) * 255);
    return '#' + (a < 16 ? '0' : '') + a.toString(16).toUpperCase() + 'D5D9DE';
}

function nfCornerSize(root) {
    const n = nfCornerState(root).text.length;
    const c = nfL().corner;
    return n <= 12 ? c[0] : n <= 18 ? c[1] : c[2];
}

// ---------- bottom bar ----------

function nfTemp(p) {
    const v = $prop(p);
    const t = Number(v);
    return v == null || isNaN(t) ? '--' : Math.round(t) + '°';
}

function nfRubberPct() { return Number(isnull($prop('benofficial2.Session.TrackRubberPct'), -1)); }
function nfRubber() { const r = nfRubberPct(); return r < 0 ? '--' : String(Math.round(r * 100)); }
function nfRubberSignVisible() { return nfRubberPct() >= 0; }

// ---------- rain ----------
// iRacing track wetness: 0 unknown, 1 dry, 2 mostly dry ... 7 extremely wet. From 2 up it shows as 1-6 pips.
// While it's wet (or raining) the Usage slot shows rain intensity instead: rubber % means nothing in the rain.
// Declared wet (race control, wet tyres allowed) fills the Wet cell blue.
const NF_WET_INK = '#B815181C', NF_PIP_OFF = '#388FA4BF', NF_PIP_OFF_INK = '#4015181C', NF_DECLARED = '#D94DB2FF';

function nfWetLevel() { return Number(isnull(nfTel('TrackWetness'), 0)); }
function nfPrecip() { return Number(isnull(nfTel('Precipitation'), 0)); }
function nfRainMode() { return nfWetLevel() >= 2 || nfPrecip() > 0; }
function nfDeclaredWet() { return nfBool(NF_TEL + 'WeatherDeclaredWet'); }

function nfUsageLabel() { return nfRainMode() ? 'Rain' : 'Usage'; }
function nfUsageLabelColor() { return nfRainMode() ? NF.blue : NF.blockLabel; }
function nfUsageText() { return nfRainMode() ? String(Math.round(nfPrecip() * 100)) : nfRubber(); }
function nfUsageColor() { return nfRainMode() ? NF.blue : NF.text; }
function nfUsagePctVisible() { return nfRainMode() || nfRubberSignVisible(); }

function nfWet() {
    const w = nfWetLevel();
    return w >= 2 ? '' : w === 1 ? 'Dry' : '--';   // wetter than dry: the pips show it
}
function nfWetPips() { return nfWetLevel() >= 2; }
function nfWetPipColor(k) {
    const on = k < nfWetLevel() - 1;
    if (nfDeclaredWet()) return on ? NF.dark : NF_PIP_OFF_INK;
    return on ? NF.blue : NF_PIP_OFF;
}
function nfWetLabel() { return nfDeclaredWet() ? 'Declared' : 'Wet'; }
function nfWetLabelColor() { return nfDeclaredWet() ? NF_WET_INK : NF.blockLabel; }
function nfWetValueColor() { return nfDeclaredWet() ? NF.dark : NF.text; }
function nfWetFill() { return nfDeclaredWet() ? NF_DECLARED : NF.clear; }

function nfWindSpeed() {
    const v = Number(nfTel('WindVel'));
    return isNaN(v) ? '--' : String(Math.round(v * 3.6));
}

// Arrow points where the wind is blowing, relative to the car's nose.
function nfWindRotation() {
    const dir = Number(nfTel('WindDir'));
    const yaw = Number(nfTel('YawNorth'));
    if (isNaN(dir) || isNaN(yaw)) return 0;
    let deg = (dir + Math.PI - yaw) * 180 / Math.PI;
    deg = ((deg % 360) + 360) % 360;
    return deg;
}

function nfCurrentLap() { return nfLap($prop('DataCorePlugin.GameData.CurrentLapTime'), '--'); }
function nfBestLap() { return nfLap($prop('benofficial2.Player.BestLapTime'), '--'); }
function nfClassBestText() { return nfLap(nfClassBest(), '--'); }
function nfLaps1Label() { return nfIsTest() ? 'Optimal' : 'Class best'; }
function nfLaps1Text(root) { return nfIsTest() ? nfLap(nfOptimal(root), '--') : nfClassBestText(); }

// Lone quali: your last lap under the board, against your best.
function nfMyLast() { return nfSecs($prop('DataCorePlugin.GameData.LastLapTime')); }
function nfMyBest() { return nfSecs($prop('benofficial2.Player.BestLapTime')); }
function nfLoneLastText() { return nfLap(nfMyLast(), '--'); }
function nfLoneLastGap() {
    const l = nfMyLast(), b = nfMyBest();
    if (!(l > 0) || !(b > 0)) return '';
    const d = l - b;
    return (d >= 0 ? '+' : NF_MINUS) + Math.abs(d).toFixed(2);
}
function nfLoneLastGapColor() {
    const l = nfMyLast(), b = nfMyBest();
    return l > 0 && b > 0 && l - b < 0.0005 ? NF.purple : NF.red;
}

// Delta to your last lap (iRacing spells it "Lastl"), not to your best.
function nfDeltaOk() { return nfBool(NF_TEL + 'LapDeltaToSessionLastlLap_OK'); }
function nfDeltaValue() { return Number(isnull(nfTel('LapDeltaToSessionLastlLap'), 0)); }

function nfDeltaText() {
    if (!nfDeltaOk()) return '--';
    const d = nfDeltaValue();
    return (d >= 0 ? '+' : NF_MINUS) + Math.abs(d).toFixed(2);
}

function nfDeltaColor() {
    if (!nfDeltaOk()) return NF.muted;
    const d = nfDeltaValue();
    return d < -0.005 ? NF.green : d > 0.005 ? NF.red : NF.text;
}

// ---------- sectors (strip above Current / Delta) ----------
// iRacing gives only the sector start points, so sectors are timed here for every car from LapDistPct and
// SessionTime, with the crossing time interpolated between frames. Purple = beat every other car in your class
// this session (and your own best), green = your best, yellow = slower. A finished lap stays up for NF_SEC_HOLD before the strip resets.
const NF_SECS = 32;  // ponytail: tracks with more sectors show the first 32
const NF_SEC_HOLD = 4;
const NF_SEC_NOW = '#8C8FA4BF', NF_SEC_TODO = '#993A424D';

function nfSecStarts(root) {
    const track = $prop('DataCorePlugin.GameRawData.SessionData.WeekendInfo.TrackName');
    // Extra Properties can fill in after the track loads, so an empty list is retried every second.
    const retry = root.sStarts && root.sStarts.length < 2 && nfNow() - root.sTried > 1000;
    if (root.sTrack !== track || retry) {
        root.sTrack = track;
        root.sTried = nfNow();
        root.sStarts = [];
        // From the iRacing Extra Properties plugin (SimHub doesn't pass iRacing's sector list through).
        // Unused slots are empty or don't go up, so the list stops there.
        for (let i = 1; i <= 64; i++) {
            const p = $prop('IRacingExtraProperties.Sector_' + format(i, '00') + '_SectorStartPct');
            if (p == null || p === '' || (i > 1 && !(Number(p) > root.sStarts[i - 2]))) break;
            root.sStarts.push(Number(p));
        }
    }
    return root.sStarts;
}

// Point-to-point tracks (hillclimbs) report LapDistPct above 1 past the finish and behind the start line, and it
// drops to 0 at the start line. Above 1 is "off the lap": going up through 1.0 is the finish, dropping from above 1
// to near 0 is the start. The start line sits somewhere between those two frames, so the start is the midpoint.
const NF_P2P_START = 0.05;

function nfSecIndex(starts, pct) {
    let i = 0;
    while (i + 1 < starts.length && pct >= starts[i + 1]) i++;
    return i;
}

function nfSecReset(root, sess) {
    root.sSess = sess;
    root.sCars = {};      // per car: { i: sector, t, p: last time and pct, from: time it entered sector i }
    root.sClassBest = {}; // class -> [best time per sector, other cars only]
    root.sMyBest = [];
    root.sMine = [];      // colours of your current lap
    root.sHold = null;
}

// Runs once per telemetry frame however many segments ask for it.
function nfSecUpdate(root) {
    const t = Number(nfTel('SessionTime')), rawSess = nfTel('SessionNum');
    // A blank frame is skipped. It used to count as a new session and wipe everyone's bests mid-race.
    if (!(t > 0) || rawSess == null || rawSess === '') return;
    if (root.sT === t) return;
    const sess = Number(rawSess);
    if (root.sSess !== sess || t < root.sT - 1) nfSecReset(root, sess);
    const dt = t - root.sT;
    root.sT = t;
    const starts = nfSecStarts(root);
    const n = starts.length;
    const pcts = nfTel('CarIdxLapDistPct'), classes = nfTel('CarIdxClass'), pits = nfTel('CarIdxOnPitRoad');
    const me = Number(nfTel('PlayerCarIdx'));
    if (n < 2 || pcts == null) return;
    for (let c = 0; c < pcts.length; c++) {
        const pct = Number(pcts[c]);
        const car = root.sCars[c];
        if (!(pct >= 0)) { delete root.sCars[c]; continue; }
        if (pct >= 1) {
            if (car && !car.off && car.i === n - 1 && car.from != null && dt <= 1 && pct - car.p < NF_P2P_START) {
                const at = car.t + (pct > car.p ? (t - car.t) * (1 - car.p) / (pct - car.p) : 0);
                const cls = classes ? classes[c] : null;
                if (cls != null) nfSecDone(root, c, c === me, cls, n - 1, at - car.from, n);
            }
            root.sCars[c] = { i: -1, t: t, p: pct, from: null, off: true };
            continue;
        }
        const i = nfSecIndex(starts, pct);
        if (!car) { root.sCars[c] = { i: i, t: t, p: pct, from: null }; continue; }
        if (car.off) {
            const crossed = i === 0 && pct < NF_P2P_START && dt <= 1;
            car.off = false;
            car.from = crossed ? car.t + (t - car.t) / 2 : null;
            if (c === me) root.sMine = [];
            car.i = i; car.t = t; car.p = pct;
            continue;
        }
        // Missed frames (SimHub busy) or pit road: this sector gets no time.
        if (dt > 1 || (pits && pits[c] == true)) car.from = null;
        if (i !== car.i) {
            const next = (car.i + 1) % n, span = ((pct - car.p) % 1 + 1) % 1;
            // No car laps in under 4s, so anything faster is a tow or reset rather than driving.
            if (i === next && span <= (t - car.t) / 4 && dt <= 1) {
                // Interpolate the moment the car crossed the boundary between the last two frames.
                const b = starts[next], run = ((b - car.p) % 1 + 1) % 1;
                const at = car.t + (span > 0 ? (t - car.t) * run / span : 0);
                const cls = classes ? classes[c] : null;  // no class: not recorded, so classes never mix
                if (car.from != null && cls != null) nfSecDone(root, c, c === me, cls, car.i, at - car.from, n);
                else if (c === me) nfSecMine(root, car.i, NF_SEC_TODO, n);
                car.from = at;
            } else {
                car.from = null;  // jumped (tow, reset, pit exit): no time for this sector
                if (c === me) root.sMine = [];
            }
            car.i = i;
        }
        car.t = t;
        car.p = pct;
    }
}

function nfSecDone(root, c, mine, cls, i, time, n) {
    const best = root.sClassBest[cls] = root.sClassBest[cls] || [];
    if (mine) {
        const my = root.sMyBest[i], pb = !(my > 0) || time <= my;
        // Purple needs another car's time to beat, so a first sector or a lone run is green, not purple.
        const col = pb && best[i] > 0 && time <= best[i] ? NF.purple : pb ? NF.green : NF.absOn;
        if (!(my > 0) || time < my) root.sMyBest[i] = time;
        nfSecMine(root, i, col, n);
    } else if (!(best[i] > 0) || time < best[i]) best[i] = time;
}

function nfSecMine(root, i, col, n) {
    root.sMine[i] = col;
    if (i === n - 1) {
        root.sHold = { cols: root.sMine, until: root.sT + NF_SEC_HOLD };
        root.sMine = [];
    }
}

function nfSecCount(root) { return Math.min(nfSecStarts(root).length, NF_SECS); }
function nfSecVisible(root, i) { const n = nfSecCount(root); return n > 1 && i < n; }

function nfSecColor(root, i) {
    nfSecUpdate(root);
    const h = root.sHold;
    if (h && root.sT < h.until) return h.cols[i] || NF_SEC_TODO;
    const car = root.sCars ? root.sCars[Number(nfTel('PlayerCarIdx'))] : null;
    if (root.sMine[i]) return root.sMine[i];
    return car && car.i === i ? NF_SEC_NOW : NF_SEC_TODO;
}

// Equal widths snapped to whole pixels, with a fixed gap between segments.
function nfSecLeft(root, i) {
    const L = nfL(), n = nfSecCount(root);
    return L.secX + Math.round(i * (L.secW + L.secGap) / n);
}
function nfSecWidth(root, i) {
    const L = nfL(), n = nfSecCount(root);
    return Math.max(1, L.secX + Math.round((i + 1) * (L.secW + L.secGap) / n) - L.secGap - nfSecLeft(root, i));
}

// ---------- your laps (test drive rows, optimal) ----------
// Times your own car's sectors the same way as the strip, but only your car, so it's cheap enough for every binding
// that needs it (each binding keeps its own copy on `root`). Keeps your last NF_TD_LAPS laps and your best lap,
// with sector times and incidents. Colours: purple = your best in that sector, green = a best when you set it,
// yellow = slower.
const NF_TD_LAPS = 3;
const NF_TD_NOW = '#8C8FA4BF', NF_TD_TODO = '#993A424D', NF_TD_CUR = '#FF8FA4BF';

function nfTdReset(root, sess) {
    root.td = { sess: sess, t: -1, i: -1, p: 0, pt: 0, from: null, off: false, cur: [], curPb: [], bad: true,
                best: [], laps: [], bestLap: null, lapNo: null, incStart: nfIncCount() };
    return root.td;
}

function nfTd(root) {
    const t = Number(nfTel('SessionTime')), rawSess = nfTel('SessionNum');
    if (!(t > 0) || rawSess == null || rawSess === '') return root.td || nfTdReset(root, -1);
    const sess = Number(rawSess);
    if (!root.td || root.td.sess !== sess || t < root.td.t - 1) nfTdReset(root, sess);
    const d = root.td;
    if (d.t === t) return d;
    const dt = d.t < 0 ? 0 : t - d.t;
    d.t = t;
    const starts = nfSecStarts(root), n = starts.length;
    const me = Number(nfTel('PlayerCarIdx'));
    const pcts = nfTel('CarIdxLapDistPct'), pits = nfTel('CarIdxOnPitRoad');
    const pct = pcts ? Number(pcts[me]) : -1;
    if (n < 2 || !(pct >= 0)) { d.i = -1; return d; }
    if (pct >= 1) {
        if (!d.off && d.i === n - 1 && d.from != null && dt <= 1 && pct - d.p < NF_P2P_START) {
            const at = d.pt + (pct > d.p ? (t - d.pt) * (1 - d.p) / (pct - d.p) : 0);
            nfTdSector(d, n - 1, at - d.from);
            nfTdLapDone(d, n);
        } else if (!d.off) nfTdAbort(d);
        d.off = true; d.from = null; d.i = -1; d.pt = t; d.p = pct;
        return d;
    }
    if (d.off) {
        const i = nfSecIndex(starts, pct), crossed = i === 0 && pct < NF_P2P_START && dt <= 1;
        d.off = false;
        d.from = crossed ? d.pt + (t - d.pt) / 2 : null;
        d.cur = []; d.curPb = []; d.bad = !crossed; d.incStart = nfIncCount();
        if (d.lapNo == null) d.lapNo = Number(isnull(nfTel('Lap'), 0));
        d.i = i; d.pt = t; d.p = pct;
        return d;
    }
    const i = nfSecIndex(starts, pct);
    if (d.i < 0) {
        d.i = i; d.p = pct; d.pt = t; d.from = null; d.cur = []; d.curPb = []; d.bad = true;
        if (d.lapNo == null) d.lapNo = Number(isnull(nfTel('Lap'), 0));
        return d;
    }
    if (dt > 1 || (pits && pits[me] == true)) { d.from = null; d.bad = true; }
    if (i !== d.i) {
        const next = (d.i + 1) % n, span = ((pct - d.p) % 1 + 1) % 1;
        if (i === next && span <= (t - d.pt) / 4 && dt <= 1) {
            const b = starts[next], run = ((b - d.p) % 1 + 1) % 1;
            const at = d.pt + (span > 0 ? (t - d.pt) * run / span : 0);
            if (d.from != null) nfTdSector(d, d.i, at - d.from);
            else d.bad = true;
            d.from = at;
            if (next === 0) nfTdLapDone(d, n);
        } else {
            nfTdAbort(d);   // tow, reset, pit exit
        }
        d.i = i;
    }
    d.pt = t;
    d.p = pct;
    return d;
}

function nfTdSector(d, i, time) {
    const my = d.best[i];
    d.cur[i] = time;
    d.curPb[i] = !(my > 0) || time <= my;
    if (!(my > 0) || time < my) d.best[i] = time;
}

// A run cut short (reset, tow): kept as a row with the sectors it finished; the next attempt starts a new row.
function nfTdAbort(d) {
    if (d.cur.some(v => v > 0)) {
        d.laps.unshift({ lap: d.lapNo, time: 0, secs: d.cur.slice(), pb: d.curPb.slice(), inc: nfIncCount() - d.incStart, partial: true });
        if (d.laps.length > NF_TD_LAPS) d.laps.length = NF_TD_LAPS;
        d.lapNo = d.lapNo != null ? d.lapNo + 1 : null;
        d.incStart = nfIncCount();
    }
    d.cur = []; d.curPb = []; d.from = null; d.bad = true;
}

function nfTdLapDone(d, n) {
    let ok = !d.bad && d.cur.length === n, time = 0;
    for (let k = 0; ok && k < n; k++) { if (!(d.cur[k] > 0)) ok = false; else time += d.cur[k]; }
    if (ok) {
        const lap = { lap: d.lapNo, time: time, secs: d.cur.slice(), pb: d.curPb.slice(), inc: nfIncCount() - d.incStart };
        d.laps.unshift(lap);
        if (d.laps.length > NF_TD_LAPS) d.laps.length = NF_TD_LAPS;
        if (!d.bestLap || time < d.bestLap.time) d.bestLap = lap;
    }
    d.cur = []; d.curPb = []; d.bad = false;
    d.lapNo = d.lapNo != null ? d.lapNo + 1 : Number(isnull(nfTel('Lap'), 0));
    d.incStart = nfIncCount();
}

// Optimal lap: your best sectors added up, once every sector has a time.
function nfOptimal(root) {
    const d = nfTd(root), n = nfSecStarts(root).length;
    let sum = 0;
    for (let k = 0; k < n; k++) { if (!(d.best[k] > 0)) return 0; sum += d.best[k]; }
    return n > 1 ? sum : 0;
}

function nfIncThisLap(root) { return Math.max(0, nfIncCount() - nfTd(root).incStart); }

// Row r: 'cur' (lap in progress), 0..2 (recent laps, newest first), 'best'. Null when there's no lap for it.
function nfTdLap(root, r) {
    const d = nfTd(root);
    if (r === 'cur') return d.i >= 0 || d.off ? { cur: true, lap: d.lapNo, secs: d.cur, pb: d.curPb } : null;
    return r === 'best' ? d.bestLap : d.laps[r] || null;
}
function nfTdIsBest(root, lap) { const d = nfTd(root); return !!(lap && !lap.partial && d.bestLap && lap.time === d.bestLap.time); }

function nfTdLapNo(root, r) { const l = nfTdLap(root, r); return l && l.lap > 0 ? String(l.lap) : ''; }
function nfTdTime(root, r) {
    const l = nfTdLap(root, r);
    if (!l) return '';
    return l.cur ? nfLap($prop('DataCorePlugin.GameData.CurrentLapTime'), '--') : l.partial ? '--' : nfLap(l.time);
}
function nfTdTimeColor(root, r) {
    const l = nfTdLap(root, r);
    return !l ? NF.text : l.cur ? NF_TD_CUR : l.partial ? NF.muted : nfTdIsBest(root, l) ? NF.purple : NF.text;
}
// Current lap: live delta to your best lap. Finished laps: off your best, or "Best".
function nfTdDelta(root, r) {
    const l = nfTdLap(root, r);
    if (!l) return '';
    if (l.cur) {
        if (!nfBool(NF_TEL + 'LapDeltaToBestLap_OK')) return '';
        const v = Number(isnull(nfTel('LapDeltaToBestLap'), 0));
        return (v >= 0 ? '+' : NF_MINUS) + Math.abs(v).toFixed(2);
    }
    if (l.partial) return '';
    if (nfTdIsBest(root, l)) return 'Best';
    const b = nfTd(root).bestLap;
    return '+' + (l.time - b.time).toFixed(2);
}
function nfTdDeltaColor(root, r) {
    const l = nfTdLap(root, r);
    if (!l) return NF.text;
    if (l.cur) return Number(isnull(nfTel('LapDeltaToBestLap'), 0)) < 0 ? NF.green : NF.red;
    return nfTdIsBest(root, l) ? NF.purple : NF.red;
}
function nfTdInc(root, r) {
    const l = nfTdLap(root, r);
    if (!l) return '';
    const n = l.cur ? nfIncThisLap(root) : l.inc;
    return n > 0 ? n + 'x' : '0';
}
function nfTdIncColor(root, r) { return nfTdInc(root, r) === '0' ? NF.muted : NF.absOn; }

// Sector chips: as wide as fits (up to chipMax), centred; times shown when they fit in the chip.
function nfTdChipW(root) {
    const L = nfL(), n = nfSecCount(root);
    return n < 1 ? 0 : Math.min(L.chipMax, Math.floor((L.chipsW - (n - 1) * L.chipGap) / n));
}
function nfTdChipVisible(root, r, i) { return nfTdLap(root, r) != null && i < nfSecCount(root) && nfSecCount(root) > 1; }
function nfTdChipLeft(root, i) {
    const L = nfL(), n = nfSecCount(root), w = nfTdChipW(root);
    const total = n * w + (n - 1) * L.chipGap;
    return L.chipsX + Math.floor((L.chipsW - total) / 2) + i * (w + L.chipGap);
}
function nfTdChipColor(root, r, i) {
    const l = nfTdLap(root, r);
    if (!l) return NF.clear;
    const v = l.secs[i];
    if (!(v > 0)) {
        const d = nfTd(root);
        return l.cur && d.i === i ? NF_TD_NOW : NF_TD_TODO;
    }
    const best = nfTd(root).best[i];
    return best > 0 && v <= best + 0.0005 ? NF.purple : l.pb[i] ? NF.green : NF.absOn;
}
function nfTdChipText(root, r, i) {
    const l = nfTdLap(root, r);
    const v = l ? l.secs[i] : 0;
    if (!(v > 0)) return '';
    const L = nfL(), w = nfTdChipW(root);
    if (w < (v >= 60 ? L.chipLong : L.chipShort)) return '';
    return v >= 60 ? nfLap(v) : v.toFixed(2);
}

// ---------- flag pop-out ----------

function nfFlagNow() {
    const on = p => isnull($prop('DataCorePlugin.GameData.' + p), 0) > 0;
    if (on('Flag_Checkered')) return 'chk';
    if (on('Flag_Black')) return 'black';
    if (on('Flag_Orange')) return 'meat';
    if (isnull(nfTel('SessionFlagsDetails.Isdebris'), 0) > 0) return 'debris';
    if (on('Flag_Yellow')) return 'yellow';
    if (on('Flag_Blue')) return 'blue';
    if (on('Flag_White')) return 'white';
    if (on('Flag_Green')) return 'green';
    return '';
}

// Slides open over NF_FLAG_MS when a flag appears, closes when it clears,
// and switches colour in place when one flag replaces another.
function nfFlag(root) {
    const now = nfNow();
    const k = nfFlagNow();
    if (root.fk === undefined) {
        root.fk = k; root.from = k; root.ft = now - NF_FLAG_MS; root.shown = k;
    }
    if (k !== root.fk) {
        root.from = root.fk; root.fk = k; root.ft = now;
        if (k !== '') root.shown = k;
    }
    const fw = nfL().flagW;
    const p = Math.min(1, (now - root.ft) / NF_FLAG_MS);
    const e = 1 - (1 - p) * (1 - p);
    let w;
    if (k === '') w = root.from === '' ? 0 : fw * (1 - e);
    else w = root.from === '' ? fw * e : fw;
    return { k: root.shown, w: w, open: k !== '' && w >= fw - 0.5 };
}

function nfFlagWidth(root) { return nfFlag(root).w; }
// Squares above the panel's top are hidden (the test drive panel is shorter).
function nfFlagRowOn(y) { return y >= nfPanelTop(); }
function nfFlagVisible(root) { return nfFlag(root).w > 0.5; }
function nfFlagColor(root) { return NF_FLAG_BASE[nfFlag(root).k] || NF.clear; }
function nfFlagPattern(root, key) { const f = nfFlag(root); return f.open && f.k === key; }
