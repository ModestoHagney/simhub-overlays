// Niftyfi.sh Settings (inside the fuel panel): the car's in-car settings in up to two centred rows, which
// setting each thumb wheel is on, and an orange cell when the Mode Switch lists don't cover every setting.
// Two mode dials: Switch 1 = left thumb, Switch 2 = right thumb. Modes are one setting each.
// Until Switch 2 has modes, the old paired modes ("TC;BB") on Switch 1 still work: left half, right half.

const NM_TEL = 'DataCorePlugin.GameRawData.Telemetry.';
const NM_MS = 'DonutzModeSwitcherPlugin.';
const NM = {
    text: '#FFE6E8EB', label: '#FF8A939E', dark: '#FF15181C', clear: '#00000000',
    sel: '#F028384A', amber: '#FFF5B83D', adjusted: '#38F5B83D', absOn: '#FFFFE04C',
};

// [setting, iRacing telemetry name, always one decimal], in display order.
// Mode Switch mode n = entry n here (1-based): keep the two in step.
// Every adjustable dc* setting SimHub knows (from its property export); buttons and toggles left out.
const NM_SETTINGS = [
    // Dash pages
    ['Dash', 'dcDashPage', 0], ['Dash 2', 'dcDashPage2', 0],
    // Traction
    ['TC', 'dcTractionControl', 0], ['TC2', 'dcTractionControl2', 0], ['TC3', 'dcTractionControl3', 0],
    ['TC4', 'dcTractionControl4', 0],
    // Brakes
    ['ABS', 'dcABS', 0], ['BB', 'dcBrakeBias', 1], ['BB fine', 'dcBrakeBiasFine', 1],
    ['Valve', 'dcPeakBrakeBias', 1], ['Misc', 'dcBrakeMisc', 0],
    // Engine
    ['Throttle', 'dcThrottleShape', 0], ['Power', 'dcEnginePower', 0], ['Mix', 'dcFuelMixture', 0],
    ['Fuel Cut', 'dcFuelCutPosition', 0], ['EB', 'dcEngineBraking', 0],
    // Hybrid
    ['Deploy', 'dcMGUKDeployMode', 0], ['Dep Fix', 'dcMGUKDeployFixed', 0], ['Regen', 'dcMGUKRegenGain', 0],
    // Diff
    ['Diff E', 'dcDiffEntry', 0], ['Diff M', 'dcDiffMiddle', 0], ['Diff X', 'dcDiffExit', 0],
    // Chassis
    ['ARB F', 'dcAntiRollFront', 0], ['ARB R', 'dcAntiRollRear', 0],
    ['WJ L', 'dcWeightJackerLeft', 0], ['WJ R', 'dcWeightJackerRight', 0],
    // Other
    ['Launch', 'dcLaunchRPM', 0], ['PS', 'dcPowerSteering', 0],
];
// Mode Switch names -> settings (compared lowercase, spaces, _ and - removed).
const NM_ALIAS = {
    bb: 'BB', brakebias: 'BB', bias: 'BB', tc: 'TC', traction: 'TC', tractioncontrol: 'TC', tc1: 'TC',
    tc2: 'TC2', tc3: 'TC3', abs: 'ABS', map: 'Throttle', throttlemap: 'Throttle', throttle: 'Throttle', throttleshape: 'Throttle', mix: 'Mix', fuelmix: 'Mix',
    deploy: 'Deploy', regen: 'Regen', eb: 'EB', enginebraking: 'EB', diffe: 'Diff E', diffentry: 'Diff E',
    diffm: 'Diff M', diffmid: 'Diff M', diffx: 'Diff X', diffexit: 'Diff X', arbf: 'ARB F', arbr: 'ARB R',
    power: 'Power', bbfine: 'BB fine', misc: 'Misc', brakemisc: 'Misc', tc4: 'TC4', fuelcut: 'Fuel Cut', cut: 'Fuel Cut',
    depfix: 'Dep Fix', deployfixed: 'Dep Fix', launch: 'Launch', launchrpm: 'Launch', ps: 'PS', powersteering: 'PS',
    dash: 'Dash', dashpage: 'Dash', dash1: 'Dash', dash2: 'Dash 2', dashpage2: 'Dash 2',
    wjl: 'WJ L', wjr: 'WJ R', valve: 'Valve', rvalve: 'Valve', rearvalve: 'Valve', peakbb: 'Valve', rbv: 'Valve',
};
const NM_MAX_CELLS = 12;   // two rows of NM_PER_ROW; must match SET_MAX in build/build_fuel.py
const NM_PER_ROW = 6;      // more than this splits into two rows, half each (the odd one on top)
const NM_ADJUSTED_MS = 4000;

// Setup mode: show an example all the time (even outside a session) to size and position the overlay.
const NM_SETUP = false;

function nmBool(p) { return isnull($prop(p), false) == true; }
function nmTel(v) { return $prop(NM_TEL + v); }
function nmUiHidden() { return (Number(isnull(nmTel('CamCameraState'), 0)) & 8) != 0; }
function nmReported(v) { return v != null && v !== '' && typeof v !== 'boolean'; }
function nmAlias(x) {
    const raw = String(isnull(x, '')).trim();
    return NM_ALIAS[raw.toLowerCase().replace(/[\s_-]/g, '')] || '';
}

function nmFormat(v, oneDecimal) {
    const n = Number(v);
    if (isNaN(n)) return String(v);
    return oneDecimal || Math.abs(n - Math.round(n)) > 0.001 ? n.toFixed(1) : String(Math.round(n));
}

// The car's settings in display order: [{ k, value }].
function nmLive() {
    const out = [];
    for (let i = 0; i < NM_SETTINGS.length; i++) {
        const s = NM_SETTINGS[i];
        const v = nmTel(s[1]);
        if (nmReported(v)) out.push({ k: s[0], value: nmFormat(v, s[2] > 0) });
    }
    return out;
}

// ---------- Mode Switch ----------

function nmSwitchProp(n, suffix) {
    const v = $prop(NM_MS + 'Switch' + n + suffix);
    return v != null || n !== 1 ? v : $prop(NM_MS + 'Switch' + suffix);
}
// Settings in the current mode's name, e.g. "TC;BB" -> ['TC', 'BB'], "ABS" -> ['ABS', ''].
function nmModeNow(n) {
    const parts = String(isnull(nmSwitchProp(n, 'Mode'), '')).split(';');
    return [nmAlias(parts[0]), nmAlias(parts[1])];
}
// Every setting a dial's list reaches, or null when the dial has no list.
// AllowedModesString is one mode name per line, the current one wrapped in ">> <<".
function nmDialReach(n) {
    const v = nmSwitchProp(n, 'AllowedModesString');
    if (v == null) return null;
    const reach = {};
    let any = false;
    String(v).split(/\r?\n/).forEach(line => {
        const name = line.replace(/>>|<</g, '').trim();
        if (!name) return;
        any = true;
        name.split(';').forEach(p => { const k = nmAlias(p); if (k) reach[k] = true; });
    });
    return any ? reach : null;
}
// Switch 2 in use = it has a list. Otherwise Switch 1's paired modes drive both thumbs.
function nmTwoDials() { return nmDialReach(2) != null; }

// ---------- state ----------

function nmState(root) {
    const now = new Date().getTime();
    if (root.s && now - root.t < 40) return root.s;
    root.t = now;
    root.s = nmWork(root, now);
    return root.s;
}

function nmSetupState() {
    const cells = [['TC', '6'], ['BB', '48.3'], ['ABS', '-2'], ['TC2', '5'], ['ARB F', '1'], ['ARB R', '15']]
        .map(c => ({ k: c[0], value: c[1], l: c[0] === 'TC', r: c[0] === 'BB', hot: false, on: false }));
    return { show: true, reason: '', value: '', cells: cells };
}

function nmWork(root, now) {
    if (NM_SETUP) return nmSetupState();
    const off = { show: false, reason: '', value: '', cells: [] };
    if (!nmBool('benofficial2.iRacingRunning') || nmUiHidden()) return off;
    const live = nmLive();
    if (live.length === 0) return off;

    // Just adjusted: the last setting whose value changed, for a few seconds.
    const vals = {};
    live.forEach(c => { vals[c.k] = c.value; });
    if (root.prev) for (const k in vals) if (root.prev[k] != null && root.prev[k] !== vals[k]) { root.recent = k; root.recentT = now; }
    root.prev = vals;
    if (root.recent && now - root.recentT > NM_ADJUSTED_MS) root.recent = null;

    // Which setting each thumb is on.
    const two = nmTwoDials();
    const m1 = nmModeNow(1);
    const left = m1[0];
    const right = two ? nmModeNow(2)[0] : m1[1];

    // iRacing reports ABS activity but not TC, so only ABS lights up.
    if (nmBool('DataCorePlugin.GameData.ABSActive')) root.absT = now;
    const absOn = root.absT != null && now - root.absT < 300;

    const cell = c => ({
        k: c.k, value: c.value, l: c.k === left, r: c.k === right,
        hot: c.k === root.recent, on: c.k === 'ABS' && absOn,
    });
    const cells = live.slice(0, NM_MAX_CELLS).map(cell);

    // Orange cell: a setting no dial reaches. Checked twice a second.
    if (root.chkT == null || now - root.chkT > 500) {
        root.chkT = now;
        root.chk = nmCheck(live, two);
    }
    return { show: true, reason: root.chk.reason, value: root.chk.value, cells: cells };
}

// The list each dial should have: this car's settings as Mode Switch mode numbers. Mode n is the
// n-th entry of NM_SETTINGS, so the list is already smallest to largest. A dial is wrong when it
// misses a setting the car has or stops on one the car doesn't.
function nmCheck(live, two) {
    const have = live.map(c => c.k);
    const want = NM_SETTINGS.map((x, i) => have.indexOf(x[0]) >= 0 ? i + 1 : 0).filter(n => n > 0).join(',');
    const wrong = reach => !reach || have.some(k => !reach[k]) || Object.keys(reach).some(k => have.indexOf(k) < 0);
    let which;
    if (!two) which = wrong(nmDialReach(1)) ? 'Set dial' : '';
    else {
        const l = wrong(nmDialReach(1)), r = wrong(nmDialReach(2));
        which = l && r ? 'Set both dials' : l ? 'Set left dial' : r ? 'Set right dial' : '';
    }
    return which ? { reason: which, value: want } : { reason: '', value: '' };
}

// ---------- bindings (pixels) ----------

function nmVisible(root) { return nmState(root).show; }
function nmHasFill(root) { return nmState(root).value !== ''; }
function nmReason(root) { return nmState(root).reason; }
function nmValue(root) { return nmState(root).value; }

// Rows the settings take (0, 1 or 2). Cheap and cached for a second: everything in the panel moves with it.
function nmRows(root) {
    const now = new Date().getTime();
    if (root.rw != null && now - root.rwT < 1000) return root.rw;
    let n = 0;
    if (NM_SETUP) n = 6;
    else if (nmBool('benofficial2.iRacingRunning') && !nmUiHidden()) {
        for (let i = 0; i < NM_SETTINGS.length; i++) if (nmReported(nmTel(NM_SETTINGS[i][1]))) n++;
    }
    n = Math.min(n, NM_MAX_CELLS);
    root.rw = n === 0 ? 0 : n <= NM_PER_ROW ? 1 : 2;
    root.rwT = now;
    return root.rw;
}

// Where cell i sits: row 0 or 1, its column, and how many cells share its row.
function nmGrid(root, i) {
    const n = nmState(root).cells.length;
    const top = n <= NM_PER_ROW ? n : Math.ceil(n / 2);
    return i < top ? { row: 0, col: i, len: top } : { row: 1, col: i - top, len: n - top };
}
function nmCell(root, i) { return nmState(root).cells[i]; }
// Cells hide behind the orange cell while the dial lists need fixing.
function nmCellOn(root, i) { return nmCell(root, i) != null && !nmHasFill(root); }
// Rows are centred in the panel.
function nmCellLeft(root, i, panelW, cellW, offset) {
    const g = nmGrid(root, i);
    return Math.round((panelW - g.len * cellW) / 2) + g.col * cellW + (offset || 0);
}
function nmCellTop(root, i, y0, y1, offset) { return (nmGrid(root, i).row ? y1 : y0) + (offset || 0); }
function nmCellLit(c) { return !!(c && (c.l || c.r || c.on || c.hot)); }
function nmCellBg(root, i) {
    const c = nmCell(root, i);
    return !c ? NM.clear : c.on ? NM.absOn : (c.l || c.r) ? NM.sel : c.hot ? NM.adjusted : NM.clear;
}
function nmCellBgOn(root, i) { return nmCellLit(nmCell(root, i)); }
function nmCellLabel(root, i) { const c = nmCell(root, i); return c ? c.k : ''; }
function nmCellValue(root, i) { const c = nmCell(root, i); return c ? c.value : ''; }
function nmCellLabelColor(root, i) {
    const c = nmCell(root, i);
    return !c ? NM.label : c.on ? NM.dark : c.hot ? NM.amber : (c.l || c.r) ? NM.text : NM.label;
}
function nmCellValueColor(root, i) {
    const c = nmCell(root, i);
    return !c ? NM.text : c.on ? NM.dark : c.hot ? NM.amber : NM.text;
}
function nmBarL(root, i) { const c = nmCell(root, i); return !!(c && c.l); }
function nmBarR(root, i) { const c = nmCell(root, i); return !!(c && c.r); }
// Divider on cell i's left: not on the first cell of a row, not next to a lit cell.
function nmDivOn(root, i) {
    if (!nmCellOn(root, i) || nmGrid(root, i).col === 0) return false;
    return !nmCellLit(nmCell(root, i)) && !nmCellLit(nmCell(root, i - 1));
}
// The orange cell covers the settings rows.
function nmFillH(root, rowH, gap) { const r = Math.max(1, nmRows(root)); return r * rowH + (r - 1) * gap; }
