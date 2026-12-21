import json
import os

# Fuel overlay: one panel. Two fuel rows and a tyre column on top, the car's settings (up to two rows) below.
# Native pixels. Row 2 has four versions (race, practice, menu, no race in the event); the script shows one at a time.
# The panel is anchored to the bottom of the frame: with fewer settings rows it gets shorter from the top,
# so every item's Top is bound to fuTop() (see NiftyfishFuel.js).
# The overlay folders live in this repo; SimHub sees them through folder links in DashTemplates.
REPO = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
DASH_DIR = os.path.join(REPO, "_Niftyfi.sh Fuel")
OUT = os.path.join(DASH_DIR, "_Niftyfi.sh Fuel.djson")
NS = "SimHub.Plugins.OutputPlugins.GraphicalDash.Models."
FONT = "Chakra Petch"
CLEAR = "#00000000"
PANEL = "#D90F1318"
LINE = "#FF2A313A"
LABEL_C = "#FF8A939E"
TEXT_C = "#FFE6E8EB"
PILL = "#FF9AA3AD"

ROWS_W = 290                    # the two fuel rows
TYRE_W = 64                     # tyre column to their right
W = ROWS_W + 4 + TYRE_W
ROW_H = 56
ROW2_Y = ROW_H + 4
FUEL_H = ROW2_Y + ROW_H         # fuel rows and tyres: 116
SET_DIV_Y = FUEL_H + 1          # line above the settings
SET_Y0 = FUEL_H + 4             # settings row 1
SET_ROW_H = 41
SET_GAP = 2
SET_Y1 = SET_Y0 + SET_ROW_H + SET_GAP
SET_STEP = SET_ROW_H + SET_GAP  # the panel shrinks by this per missing row
H = SET_Y1 + SET_ROW_H + 2      # 206: room for two settings rows
CELL_W = 58                     # six to a row
SET_MAX = 12                    # must match NM_MAX_CELLS in NiftyfishSettings.js
BAR_W, BAR_IN, BAR_Y, BAR_B = 3, 4, 18, 4  # orange bar on the edge of the setting a thumb is on;
                                          # beside the value only (starts below the label), so wide labels never hit it
INK, INK_SUB = "#FF15181C", "#B815181C"
ORANGE_FILL, ORANGE_BAR, SEL = "#D9FF8C00", "#FFFF8C00", "#F028384A"
PAD = 3
STRIP = 15                      # row 1: tank bar strip above the cells
COLS = [56, 60, 54, 54, 60]     # both rows use the same columns
LABEL, VALUE, SMALL = 11.9, 17.5, 10.5
DIV_PX = 2


def js(expr):
    return {"Formula": {"JSExt": 1, "Interpreter": 1, "Expression": "return " + expr + ";"}, "Mode": 2}


def common(name, x, y, w, h):
    return {"Height": float(h), "Left": float(x), "Top": float(y), "Visible": True, "BlinkPhasisInverted": False,
            "Width": float(w), "Name": name, "RenderingSkip": 0, "MinimumRefreshIntervalMS": 0.0}


def binds(b):
    return {k: js(v) for k, v in b.items()} if b else None


def rect(name, x, y, w, h, bg, r=None, bind=None):
    item = {"$type": NS + "RectangleItem, SimHub.Plugins", "IsRectangleItem": True, "BackgroundColor": bg}
    style = {"BorderColor": CLEAR}
    if r:
        tl, tr, br, bl = r if isinstance(r, tuple) else (r, r, r, r)
        style.update({"RadiusTopLeft": tl, "RadiusTopRight": tr, "RadiusBottomRight": br, "RadiusBottomLeft": bl})
    item["BorderStyle"] = style
    item.update(common(name, x, y, w, h))
    if bind:
        item["Bindings"] = binds(bind)
    return item


def text(name, x, y, w, h, sample, size, color=TEXT_C, align=1, weight="Medium", bind=None, mono=False):
    item = {"$type": NS + "TextItem, SimHub.Plugins", "IsTextItem": True, "Font": FONT, "FontWeight": weight,
            "FontSize": size, "Text": sample, "TextColor": color, "HorizontalAlignment": align, "VerticalAlignment": 1}
    if mono:
        item.update({"UseMonospacedText": True, "CharWidth": round(size * 0.6, 1),
                     "SpecialCharsWidth": round(size * 0.31, 1), "SpecialChars": ":. "})
    item["BackgroundColor"] = CLEAR
    item["BorderStyle"] = {"BorderColor": CLEAR}
    item.update(common(name, x, y, w, h))
    if bind:
        item["Bindings"] = binds(bind)
    return item


def layer(name, children, visible=None):
    item = {"$type": NS + "Layer, SimHub.Plugins", "Group": True, "Repetitions": 0, "Childrens": children,
            "Visible": True, "BlinkPhasisInverted": False, "Name": name, "RenderingSkip": 0,
            "MinimumRefreshIntervalMS": 0.0}
    if visible:
        item["Bindings"] = binds({"Visible": visible})
    return item


def cells(prefix, y0, spec, label_color, div_color, cols=COLS):
    """spec: list of (label, sample, value_bindings, label_bindings) per column."""
    items, x = [], PAD
    for i, (lab, sample, vbind, lbind) in enumerate(spec):
        w = cols[i]
        if i:
            items.append(rect("%s_Div%d" % (prefix, i), x - DIV_PX // 2, y0 + 8, DIV_PX, 41 - 16, LINE,
                              bind={"BackgroundColor": div_color}))
        lb = {"TextColor": label_color}
        lb.update(lbind or {})
        items.append(text("%s_%s_Label" % (prefix, lab.replace(" ", "")), x, y0 + 3, w, 14, lab, LABEL, LABEL_C,
                          bind=lb))
        items.append(text("%s_%s_Value" % (prefix, lab.replace(" ", "")), x, y0 + 17, w, 21, sample, VALUE,
                          weight="SemiBold", mono=True, bind=vbind))
        x += w
    return items


def row1():
    y = STRIP
    track_x, track_w = 9, ROWS_W - 9 - 38
    items = [
        rect("Row1_Alert", 0, 0, ROWS_W + 2, ROW_H + 1, CLEAR, r=(7, 0, 0, 0), bind={"BackgroundColor": "fuRow1Alert()"}),
        rect("Tank_Track", track_x, 6, track_w, 6, "#2E8FA4BF", r=3, bind={"BackgroundColor": "fuTankTrack()"}),
        rect("Tank_Fill", track_x, 6, 100, 6, "#FF33C3D6", r=3,
             bind={"BackgroundColor": "fuTankColor()", "Width": "fuTankW(%d)" % track_w}),
        text("Tank_Size", ROWS_W - 9 - 30, 3, 30, 12, "120", SMALL, LABEL_C, align=2,
             bind={"Text": "fuTankSize()", "TextColor": "fuLabelColor()"}),
    ]
    items += cells("Row1", y, [
        ("Fuel", "48.2", {"Text": "fuFuelText()", "TextColor": "fuPlain()"}, None),
        ("Per lap", "2.84", {"Text": "fuPerLapText()", "TextColor": "fuDimOr(fuReady())"}, None),
        ("Last", "2.79", {"Text": "fuLastText()", "TextColor": "fuLastColor()"}, None),
        ("Laps", "17.0", {"Text": "fuLapsText()", "TextColor": "fuDimOr(fuReady())"}, None),
        ("Finish", "+2.2", {"Text": "fuCell5Text()", "TextColor": "fuCell5Color()"}, {"Text": "fuCell5Label()"}),
    ], "fuLabelColor()", "fuDivColor()")
    return layer("Row 1", items, visible="fuInCar()")


def row2():
    y = ROW2_Y
    # Set cell: the label sits on a grey pill when auto fuel is on (label reads "Auto").
    set_x = PAD + COLS[0]
    pill_w = 38
    items = [rect("Set_Pill", set_x + (COLS[1] - pill_w) // 2, y + 3, pill_w, 14, PILL, r=3,
                  bind={"Visible": "fuAuto()"})]
    items += cells("Row2", y, [
        ("Est", "18.2", {"Text": "fuEstText()", "TextColor": "fuEstColor()"}, None),
        ("Set", "20.0", {"Text": "fuSetText()", "TextColor": "fuSetColor()"},
         {"Text": "fuSetLabel()", "TextColor": "fuSetLabelColor()"}),
        ("Stops", "1", {"Text": "fuStopsText()"}, None),
        ("Target", "2.73", {"Text": "fuTargetText()", "TextColor": "fuTargetColor()"}, None),
        ("Avg 5", "2.76", {"Text": "fuAvgText()", "TextColor": "fuAvgColor()"}, None),
    ], "'%s'" % LABEL_C, "'%s'" % LINE)
    # Window bar along the bottom: open lap · bar · close lap, with a tick for the current lap.
    # With no stop needed only the track and the tick show (race progress).
    lap_w, gap = 24, 7
    bar_x = 9 + lap_w + gap
    bar_w = ROWS_W - 9 - lap_w - gap - bar_x
    by = y + ROW_H - 5 - 9      # 5px bar, centred in a 12px strip 5px above the bottom
    items += [
        text("Win_Open", 9, by - 3, lap_w, 12, "L21", SMALL, LABEL_C, align=0,
             bind={"Text": "fuWinOpenText()", "TextColor": "fuWinOpenColor()", "Visible": "fuStopNeeded()"}),
        text("Win_Close", ROWS_W - 9 - lap_w, by - 3, lap_w, 12, "L27", SMALL, LABEL_C, align=2,
             bind={"Text": "fuWinCloseText()", "Visible": "fuStopNeeded()"}),
        rect("Win_Track", bar_x, by, bar_w, 5, "#2E8FA4BF", r=3),
        rect("Win_Window", bar_x, by, 40, 5, "#808FA4BF", r=3,
             bind={"BackgroundColor": "fuWinColor()", "Left": "fuWinLeft(%d, %d)" % (bar_x, bar_w),
                   "Width": "fuWinW(%d)" % bar_w, "Visible": "fuStopNeeded()"}),
        rect("Win_NowEdge", bar_x, by - 4, 4, 13, "#9915181C", r=1,
             bind={"Left": "fuNowLeft(%d, %d) - 1" % (bar_x, bar_w)}),
        rect("Win_Now", bar_x, by - 3, 2, 11, "#FFFFFFFF", r=1,
             bind={"Left": "fuNowLeft(%d, %d)" % (bar_x, bar_w)}),
    ]
    return layer("Row 2 race", items, visible="fuInRace()")  # always visible in a race (user's call, 2026-10-03)


def estimate(name, prefix, spec, cols, visible):
    """A row 2 for outside the race: cells, and a line under them saying what the estimate is based on."""
    y = ROW2_Y
    items = cells(prefix, y, spec, "'%s'" % LABEL_C, "'%s'" % LINE, cols)
    items.append(text(prefix + "_Note", 9, y + 39, ROWS_W - 18, 12, "45 min · lap 1:32.4", SMALL, LABEL_C,
                      bind={"Text": "fuNote()"}))
    return layer(name, items, visible=visible)


def row2_estimates():
    race = [
        ("Race", "~30", {"Text": "fuRaceLapsText()", "TextColor": "fuDashDim(fuRaceLapsText())"}, None),
        ("Need", "88.6", {"Text": "fuRaceNeedText()", "TextColor": "fuDashDim(fuRaceNeedText())"}, None),
        ("Stops", "0", {"Text": "fuRaceStopsText()", "TextColor": "fuDashDim(fuRaceStopsText())"}, None),
    ]
    setup = ("Setup", "60.0", {"Text": "fuSetupText()", "TextColor": "fuSetupColor()"}, None)
    lengths = [("Len%d" % i, "28.4", {"Text": "fuLenText(%d)" % i, "TextColor": "fuLenColor(%d)" % i},
                {"Text": "fuLenLabel(%d)" % i}) for i in range(len(COLS))]
    return [
        estimate("Row 2 practice", "Prac", race, [95, 95, 94], "fuInPractice() && fuHasRace()"),
        estimate("Row 2 menu", "Menu", race + [setup], [71, 71, 71, 71], "fuMenu() && fuHasRace()"),
        estimate("Row 2 no race", "Lone", lengths, COLS, "!fuInRace() && !fuHasRace()"),
    ]


def tyres():
    """Tyre column: % tread left (from the last stop) in each tyre, green when ticked to change; compound and sets below."""
    x0 = ROWS_W + 4
    tw, th, gx, gy = 24, 30, 6, 4
    left = x0 + (TYRE_W - (2 * tw + gx)) // 2
    items = [text("Tyres_Label", x0, 5, TYRE_W, 14, "Tyres", LABEL, LABEL_C)]
    for k, c in enumerate(("LF", "RF", "LR", "RR")):
        x = left + (k % 2) * (tw + gx)
        y = 22 + (k // 2) * (th + gy)
        items += [rect("Tyre_%s_Bg" % c, x, y, tw, th, "#388FA4BF", r=4, bind={"BackgroundColor": "fuTyreBg('%s')" % c}),
                  text("Tyre_%s" % c, x, y, tw, th, "64", LABEL, weight="SemiBold", mono=True,
                       bind={"Text": "fuTyreText('%s')" % c, "TextColor": "fuTyreFg('%s')" % c})]
    items += [text("Tyres_Compound", x0, 89, TYRE_W, 13, "Hard", LABEL, weight="SemiBold",
                   bind={"Text": "fuCompound()", "TextColor": "fuCompoundColor()"}),
              text("Tyres_Sets", x0, 101, TYRE_W, 11, "2 sets", SMALL, LABEL_C, bind={"Text": "fuSetsText()"})]
    return layer("Tyres", items, visible="fuInCar()")


def settings():
    """The car's settings: up to two centred rows of CELL_W cells; the orange cell covers them when the
    Mode Switch lists need fixing. Positions come from NiftyfishSettings.js."""
    items = [rect("Set_Line", 9, SET_DIV_Y, W - 18, DIV_PX, LINE),
             rect("Set_Fill", PAD, SET_Y0, W - 2 * PAD, SET_ROW_H, ORANGE_FILL, r=5,
                  bind={"Visible": "nmHasFill(root)", "Height": "nmFillH(root, %d, %d)" % (SET_ROW_H, SET_GAP)}),
             text("Set_FillReason", PAD, SET_Y0 + 3, W - 2 * PAD, 14, "Set both dials", LABEL, INK_SUB,
                  bind={"Text": "nmReason(root)", "Visible": "nmHasFill(root)"}),
             text("Set_FillValue", PAD, SET_Y0 + 17, W - 2 * PAD, 21, "3,7,8", VALUE, INK, weight="SemiBold",
                  bind={"Text": "nmValue(root)", "Visible": "nmHasFill(root)"})]
    for i in range(SET_MAX):
        x0 = PAD + (i % 6) * CELL_W
        left = lambda off: "nmCellLeft(root, %d, %d, %d, %d)" % (i, W, CELL_W, off)
        top = lambda off: "nmCellTop(root, %d, %d, %d, %d)" % (i, SET_Y0, SET_Y1, off)
        cell = [
            rect("Cell%d_Div" % i, x0 - 1, SET_Y0 + 8, DIV_PX, SET_ROW_H - 16, LINE,
                 bind={"Left": left(-1), "Top": top(8), "Visible": "nmDivOn(root, %d)" % i}),
            rect("Cell%d_Bg" % i, x0 + 1, SET_Y0, CELL_W - 2, SET_ROW_H, SEL, r=4,
                 bind={"Left": left(1), "Top": top(0), "BackgroundColor": "nmCellBg(root, %d)" % i,
                       "Visible": "nmCellBgOn(root, %d)" % i}),
            rect("Cell%d_BarL" % i, x0 + BAR_IN, SET_Y0 + BAR_Y, BAR_W, SET_ROW_H - BAR_Y - BAR_B, ORANGE_BAR, r=2,
                 bind={"Left": left(BAR_IN), "Top": top(BAR_Y), "Visible": "nmBarL(root, %d)" % i}),
            rect("Cell%d_BarR" % i, x0 + CELL_W - BAR_IN - BAR_W, SET_Y0 + BAR_Y, BAR_W, SET_ROW_H - BAR_Y - BAR_B, ORANGE_BAR, r=2,
                 bind={"Left": left(CELL_W - BAR_IN - BAR_W), "Top": top(BAR_Y), "Visible": "nmBarR(root, %d)" % i}),
            text("Cell%d_Label" % i, x0, SET_Y0 + 3, CELL_W, 14, "BB", LABEL, LABEL_C,
                 bind={"Text": "nmCellLabel(root, %d)" % i, "TextColor": "nmCellLabelColor(root, %d)" % i,
                       "Left": left(0), "Top": top(3)}),
            text("Cell%d_Value" % i, x0, SET_Y0 + 17, CELL_W, 21, "48.3", VALUE, weight="SemiBold",
                 bind={"Text": "nmCellValue(root, %d)" % i, "TextColor": "nmCellValueColor(root, %d)" % i,
                       "Left": left(0), "Top": top(17)}),
        ]
        items.append(layer("Cell%d" % i, cell, visible="nmCellOn(root, %d)" % i))
    return layer("Settings", items, visible="nmRows(root) > 0")


def anchor(item):
    """Binds every item's Top to fuTop(): the panel moves down by a row's height for each missing settings row.
    Settings cells already work out their own Top; their bindings get the same shift added."""
    if item.get("Childrens") is not None:
        for c in item["Childrens"]:
            anchor(c)
        return item
    b = item.setdefault("Bindings", {})
    if "Top" in b:
        expr = b["Top"]["Formula"]["Expression"][len("return "):-1]
        b["Top"] = js("fuTop(root, %s)" % expr)
    else:
        b["Top"] = js("fuTop(root, %d)" % item["Top"])
    return item


def panel():
    # Out of the car (menu) row 1 and the tyres are hidden, so the panel starts at row 2.
    top = "fuShift(root) + (fuInCar() ? 0 : %d)" % ROW2_Y
    bg = rect("Panel_Bg", 0, 0, W, H, PANEL, r=7, bind={"Top": top, "Height": "%d - (%s)" % (H, top)})
    lines = [rect("Fuel_Line", 9, ROW_H + 1, ROWS_W - 18, DIV_PX, LINE),
             rect("Tyres_Line", ROWS_W + 1, 8, DIV_PX, FUEL_H - 16, LINE)]
    body = [anchor(x) for x in [layer("Lines", lines, visible="fuInCar()"), row1(), row2()]
            + row2_estimates() + [tyres(), settings()]]
    return layer("Fuel", [bg] + body, visible="fuShow()")


def build():
    return {
        "DashboardDebugManager": {"_dashSettingsStores": {}},
        "Version": 2,
        "Id": "7c2d9e41-5a3b-4f86-b0d2-1e9a8c6f3b57",
        "BaseHeight": H,
        "BaseWidth": W,
        "BackgroundColor": "#FF000000",
        "Screens": [{
            "RenderingSkip": 0, "Name": "Screen", "InGameScreen": True, "IdleScreen": True, "PitScreen": False,
            "ScreenId": "3e8b1f6a-9d24-4c71-8a5e-0b7f2d4c9e13", "AllowOverlays": True,
            "IsForegroundLayer": False, "IsOverlayLayer": False,
            "OverlayTriggerExpression": {"Expression": ""}, "ScreenEnabledExpression": {"Expression": ""},
            "OverlayMaxDuration": 0, "OverlayMinDuration": 0, "IsBackgroundLayer": False,
            "BackgroundColor": CLEAR, "Items": [panel()],
            "MinimumRefreshIntervalMS": 0.0,
        }],
        "SnapToGrid": False, "HideLabels": False, "ShowForeground": True, "ForegroundOpacity": 100.0,
        "ShowBackground": False, "BackgroundOpacity": 100.0, "ShowBoundingRectangles": False, "GridSize": 10,
        "Images": [],
        "Metadata": {
            "SettingsBuilder": {"Settings": [], "IsEditMode": False}, "ScreenCount": 1.0,
            "InGameScreensIndexs": [0], "IdleScreensIndexs": [0], "MainPreviewIndex": 0, "IsOverlay": True,
            "OverlaySizeWarning": False, "MetadataVersion": 2.0, "EnableOnDashboardMessaging": True,
            "PitScreensIndexs": [], "PreferredTouchMode": 0, "SimHubVersion": "9.12.8",
            # Title None: SimHub lists it by folder name (with the _ prefix).
            "Title": None, "Width": float(W), "Height": float(H), "DashboardVersion": "",
        },
        "ShowOnScreenControls": True, "IsOverlay": True, "EnableClickThroughOverlay": True,
        "EnableOnDashboardMessaging": True, "UseStrictJSIsolation": False, "UseStrictJSIsolationWarning": True,
    }


if __name__ == "__main__":
    with open(os.path.join(DASH_DIR, "JavascriptExtensions", "NiftyfishFuel.js"), encoding="utf-8") as f:
        src = f.read()
    assert "const FU_SET_STEP = %d;" % SET_STEP in src and "const FU_NO_SET = %d;" % (H - FUEL_H) in src, \
        "set FU_SET_STEP = %d and FU_NO_SET = %d in NiftyfishFuel.js" % (SET_STEP, H - FUEL_H)
    with open(OUT, "w", encoding="utf-8") as f:
        json.dump(build(), f, ensure_ascii=True, separators=(",", ":"))
    print("wrote", OUT, "(%dx%d)" % (W, H))
