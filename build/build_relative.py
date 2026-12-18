import json
import os

# The overlay folders live in this repo; SimHub sees them through folder links in DashTemplates.
REPO = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
DASH_DIR = os.path.join(REPO, "_Niftyfi.sh Relative")
OUT = os.path.join(DASH_DIR, "_Niftyfi.sh Relative.djson")
NS = "SimHub.Plugins.OutputPlugins.GraphicalDash.Models."
FONT = "Chakra Petch"
ICON_FONT = "Segoe MDL2 Assets"

C_TEXT = "#FFE6E8EB"
C_LABEL = "#FF7C8591"
# Block labels ("Track", "Best", ...): design units, ~12px Medium once scaled.
C_BLOCK_LABEL = "#FF8A939E"
LABEL_SIZE = 17
LABEL_Y = 4
LABEL_H = 20
# Block values sit below the label.
VALUE_Y = 24
VALUE_H = 30
LABEL_WEIGHT = "Medium"
C_POS = "#FF9AA3AD"
C_PURPLE = "#FFC77DFF"
C_DARK = "#FF15181C"
C_PANEL = "#D90F1318"
C_LINE = "#FF2A313A"
C_ME = "#F028384A"
CLEAR = "#00000000"  # transparent black: transparent white can leave light halos on anti-aliased edges

GAP = 8
ROW_GAP = 5.7  # vertical gap between the four rows (~4px once scaled)
CHIP_H = 58.25
ROW_H = 40
SLOT_W = 66
FLAG_W = 75
SQ = 15

# Cell widths (including their own padding), matching the preview.
TOP_CELLS = [("SoF", 80), ("Left", 100), ("Lap", 120), ("Pos", 120)]
INC_W = 80
COND_CELLS = [("Track", 76), ("Air", 70), ("Usage", 86), ("Wet", 110), ("Wind", 84)]
LAPS1_CELLS = [("Class best", 124), ("Best", 124)]
LAPS2_CELLS = [("Current", 124), ("Delta", 96)]
FUEL_CELLS = [("Fuel", 80), ("Per lap", 86), ("Laps", 76), ("Add", 76), ("Stops", 70), ("Window", 86)]


def block_w(cells):
    return sum(w for _, w in cells) + 8


W = block_w(COND_CELLS) + 2 * GAP + block_w(LAPS1_CELLS) + GAP + block_w(LAPS2_CELLS)
TOP_Y = 0
PANEL_Y = TOP_Y + CHIP_H + ROW_GAP
PANEL_PAD = 12
LEADER_Y = PANEL_Y + PANEL_PAD
DIVIDER_Y = LEADER_Y + ROW_H + 6
ROWS_Y = DIVIDER_Y + 1 + 6
PANEL_H = (ROWS_Y + 7 * ROW_H + PANEL_PAD) - PANEL_Y
# The Current / Delta block is taller to fit the sector strip above its labels; the rest of the row lines up
# with its bottom. It sits a little closer to the relative than the other rows do.
SEC_H = 14
LAP_Y = PANEL_Y + PANEL_H + 2.85
BOTTOM_Y = LAP_Y + SEC_H
SEC_Y = LAP_Y + 8
SEC_BAR_H = 8
SEC_IN = 14  # strip inset from the block's sides
SEC_GAP = 3
FUEL_Y = BOTTOM_Y + CHIP_H + ROW_GAP
BASE_H = FUEL_Y + CHIP_H
FLAG_X = W + GAP

# Everything above is in design units; the dashboard is written at TARGET_H pixels high.
K = 400 / 570  # scale set when the user ran the overlay 400px high; keep it fixed
FLAG_SQ = 10
FLAG_PX_W = 5 * FLAG_SQ
LAYOUT_JS = os.path.join(DASH_DIR, "JavascriptExtensions", "NiftyfishLayout.js")


def s(v):
    return int(round(v * K))


def fs(v):
    return round(v * K, 1)


TARGET_H = s(BASE_H)

# Relative row columns: (x, width) from the panel's left edge.
COLS = {}
_x = 6 + 8 + 20 + 7
NAME_W = W - 671
for key, width in [("gain", 40), ("number", 58), ("name", NAME_W), ("status", 44), ("talk", 30),
                   ("lic", 76), ("ir", 58), ("irc", 52), ("tyre", 20), ("lap", 100), ("gap", 64)]:
    COLS[key] = (_x, width)
    _x += width + 7

MONO = {17: (10.0, 5.5), 21: (12.5, 6.5), 22: (13.2, 7.0), 24: (14.4, 7.7), 25: (15.0, 8.0)}
VALUE_SIZE = 25  # block values (~17.5px once scaled)


def js(expr):
    return {"Formula": {"JSExt": 1, "Interpreter": 1, "Expression": "return " + expr + ";"}, "Mode": 2}


def common(name, x, y, w, h, raw=False):
    if not raw:
        x, y, w, h = s(x), s(y), s(x + w) - s(x), s(y + h) - s(y)
    return {"Height": float(max(h, 1)), "Left": float(x), "Top": float(y), "Visible": True,
            "BlinkPhasisInverted": False, "Width": float(max(w, 1)), "Name": name,
            "RenderingSkip": 0, "MinimumRefreshIntervalMS": 0.0}


def radius(r, raw=False):
    if r is None:
        return {}
    tl, tr, br, bl = r if isinstance(r, tuple) else (r, r, r, r)
    sc = (lambda v: v) if raw else (lambda v: max(1, s(v)) if v else 0)
    return {"RadiusTopLeft": sc(tl), "RadiusTopRight": sc(tr), "RadiusBottomRight": sc(br), "RadiusBottomLeft": sc(bl)}


def rect(name, x, y, w, h, bg, r=None, border=None, bind=None, raw=False, border_expr=None):
    item = {"$type": NS + "RectangleItem, SimHub.Plugins", "IsRectangleItem": True, "BackgroundColor": bg}
    style = {"BorderColor": border[1] if border else CLEAR}
    if border:
        bw = border[0] if raw else max(1, s(border[0]))
        style.update({"BorderTop": bw, "BorderBottom": bw, "BorderLeft": bw, "BorderRight": bw})
    style.update(radius(r, raw))
    if border_expr:
        style["Bindings"] = {"BorderColor": js(border_expr)}
    item["BorderStyle"] = style
    item.update(common(name, x, y, w, h, raw))
    if bind:
        item["Bindings"] = bind
    return item


def text(name, x, y, w, h, sample, size, color=C_TEXT, align=0, weight=None, font=FONT, bg=CLEAR,
         r=None, bind=None, mono=False, rotation=None):
    item = {"$type": NS + "TextItem, SimHub.Plugins", "IsTextItem": True, "Font": font}
    if weight:
        item["FontWeight"] = weight
    item.update({"FontSize": fs(size), "Text": sample, "TextColor": color,
                 "HorizontalAlignment": align, "VerticalAlignment": 1})
    if mono:
        cw, sw = MONO[size]
        item.update({"UseMonospacedText": True, "CharWidth": fs(cw), "SpecialCharsWidth": fs(sw), "SpecialChars": ":. "})
    if rotation is not None:
        item["Rotation"] = float(rotation)
    item["BackgroundColor"] = bg
    if r is not None:
        item["BorderStyle"] = dict({"BorderColor": CLEAR}, **radius(r))
    item.update(common(name, x, y, w, h))
    if bind:
        item["Bindings"] = bind
    return item


def layer(name, children, visible=None, group=True):
    item = {"$type": NS + "Layer, SimHub.Plugins", "Group": group, "Repetitions": 0, "Childrens": children,
            "Visible": True, "BlinkPhasisInverted": False, "Name": name, "RenderingSkip": 0,
            "MinimumRefreshIntervalMS": 0.0}
    if visible:
        item["Bindings"] = {"Visible": js(visible)}
    return item


def label_item(name, x, y, w, label, bind=None):
    return text(name + "_Label", x, y + LABEL_Y, w, LABEL_H, label, LABEL_SIZE, C_BLOCK_LABEL, align=1,
                weight=LABEL_WEIGHT, bind=bind)


def value_item(name, x, y, w, sample, expr, color=C_TEXT, color_expr=None, mono=True, extra=None):
    bind = {"Text": js(expr)}
    if color_expr:
        bind["TextColor"] = js(color_expr)
    if extra:
        bind.update(extra)
    return text(name + "_Value", x, y + VALUE_Y, w, VALUE_H, sample, VALUE_SIZE, color, align=1, weight="SemiBold", bind=bind, mono=mono)


LINE_W = 2  # 1px lines vanish when the overlay is scaled down


DIV_PX = 2  # exact divider width: scaling + rounding otherwise gives a mix of 1px and 2px lines


def divider(name, x, y, bind=None):
    item = rect(name, x - 1, y + 12, LINE_W, CHIP_H - 24, C_LINE, bind=bind)
    item.update({"Left": float(s(x) - DIV_PX // 2), "Width": float(DIV_PX)})
    return item


def chip(name, x, y, cells, bg_expr=None, outline_expr=None):
    bw = block_w([(c["label"], c["w"]) for c in cells])
    items = [rect(name + "_Bg", x, y, bw, CHIP_H, C_PANEL, r=10,
                  bind={"BackgroundColor": js(bg_expr)} if bg_expr else None)]
    if outline_expr:
        # Border-only shapes on top of the background (one shape doing both leaves seams at the corners).
        # Drawn twice so the anti-aliased corner pixels come out as solid as the straight edges.
        for k in (1, 2):
            items.append(rect(name + "_Outline%d" % k, x, y, bw, CHIP_H, CLEAR, r=10, border=(4, CLEAR),
                              border_expr=outline_expr))
    cx = x + 4
    for i, c in enumerate(cells):
        tag = name + "_" + c["label"].replace(" ", "")
        if i:
            items.append(divider(tag + "_Div", cx, y))
        if "fill_expr" in c:
            # Cell fill, full height, exactly between the dividers (they're 2px, centred on the cell edges).
            fx0, fx1 = s(cx) + DIV_PX // 2, s(cx + c["w"]) - DIV_PX // 2
            items.append(dict(rect(tag + "_Fill", cx, y, c["w"], CHIP_H, CLEAR, bind={"BackgroundColor": js(c["fill_expr"])}),
                              Left=float(fx0), Width=float(fx1 - fx0)))
        if "label_pill" in c:
            # When the expression is true the label swaps to label_on ("Auto") on a pill, in ink.
            pw = 52
            on = c["label_pill"]
            items.append(rect(tag + "_LabelPill", cx + (c["w"] - pw) / 2, y + LABEL_Y, pw, LABEL_H, "#FF9AA3AD", r=5,
                              bind={"Visible": js(on)}))
            items.append(label_item(tag, cx, y, c["w"], c["label"],
                                    bind={"Text": js("%s ? '%s' : '%s'" % (on, c["label_on"], c["label"])),
                                          "TextColor": js("%s ? '%s' : '%s'" % (on, C_DARK, C_BLOCK_LABEL))}))
        else:
            lb = c.get("label_bind")
            items.append(label_item(tag, cx, y, c["w"], c["label"], bind={k: js(v) for k, v in lb.items()} if lb else None))
        if "value" in c:
            items.append(value_item(tag, cx, y, c["w"], c.get("sample", "--"), c["value"],
                                    c.get("color", C_TEXT), c.get("color_expr"), c.get("mono", True)))
        items += c.get("extra_items", lambda cx: [])(cx)
        cx += c["w"]
    return layer(name, items)


# ---------- relative rows ----------

def row(slot, y):
    s = "'L'" if slot == "L" else str(slot)
    me = slot == 0
    tag = "Leader" if slot == "L" else ("You" if me else ("Ahead" if slot < 0 else "Behind") + str(abs(slot)))
    a = "root, " + s
    col = lambda k: COLS[k]
    items = []
    if me:
        items.append(rect(tag + "_Highlight", 6, y, W - 12, ROW_H, C_ME, r=7))
    items.append(text(tag + "_Tab", 0, y + 3, 34, 34, "5", 21, C_DARK, align=1, weight="SemiBold",
                      bg="#FF8FA4BF", r=(0, 6, 6, 0), mono=True,
                      bind={"Text": js("nfPos(" + a + ")"), "TextColor": js("nfTabFg(" + a + ")"),
                            "BackgroundColor": js("nfTabBg(" + a + ")")}))
    items += [
        text(tag + "_Gain", col("gain")[0], y, col("gain")[1], ROW_H, "", 17, mono=True,
             bind={"Text": js("nfGainText(" + a + ")"), "TextColor": js("nfGainColor(" + a + ")")}),
        text(tag + "_Number", col("number")[0], y, col("number")[1], ROW_H, "#27", 21, C_LABEL, mono=True,
             bind={"Text": js("nfNumber(" + a + ")"), "TextColor": js("nfNumberColor(" + a + ")")}),
        text(tag + "_Name", col("name")[0], y, col("name")[1], ROW_H, "Driver Name", 21,
             weight="SemiBold" if me else None,
             bind={"Text": js("nfName(" + a + ")"), "TextColor": js("nfNameColor(" + a + ")")}),
        text(tag + "_Status", col("status")[0], y, col("status")[1], ROW_H, "", 15, align=1, weight="Bold",
             bind={"Text": js("nfStatus(" + a + ")"), "TextColor": js("nfStatusColor(" + a + ")")}),
        text(tag + "_Talking", col("talk")[0], y, col("talk")[1], ROW_H, "\ue767", 17, font=ICON_FONT, align=1,
             bind={"Visible": js("nfTalking(" + a + ")")}),
        text(tag + "_License", col("lic")[0], y + 5, col("lic")[1], ROW_H - 10, "A 2.9", 17, "#FF2F9BFF", align=1,
             weight="SemiBold", bg="#332F9BFF", r=6, mono=True,
             bind={"Text": js("nfLicText(" + a + ")"), "TextColor": js("nfLicColor(" + a + ")"),
                   "BackgroundColor": js("nfLicBg(" + a + ")")}),
        text(tag + "_iRating", col("ir")[0], y, col("ir")[1], ROW_H, "2.6k", 17, "#FFC4CAD1", align=2, mono=True,
             bind={"Text": js("nfIRating(" + a + ")")}),
        text(tag + "_iRChange", col("irc")[0], y, col("irc")[1], ROW_H, "", 17, mono=True,
             bind={"Text": js("nfIRChangeText(" + a + ")"), "TextColor": js("nfIRChangeColor(" + a + ")")}),
        text(tag + "_Tyre", col("tyre")[0], y, col("tyre")[1], ROW_H, "", 17, align=1, weight="SemiBold",
             bind={"Text": js("nfTyre(" + a + ")"), "TextColor": js("nfTyreColor(" + a + ")")}),
        text(tag + "_Lap", col("lap")[0], y, col("lap")[1], ROW_H, "1:42.61", 21, C_POS, align=2, mono=True,
             bind={"Text": js("nfLapText(" + a + ")"), "TextColor": js("nfLapColor(" + a + ")")}),
        text(tag + "_Gap", col("gap")[0], y, col("gap")[1], ROW_H, "", 21, align=2, weight="SemiBold", mono=True,
             bind={"Text": js("nfGapText(" + a + ")"), "TextColor": js("nfGapColor(" + a + ")")}),
    ]
    return layer("Row " + tag, items, visible="nfRowVisible(" + a + ")")


def relative():
    items = [rect("Panel", 0, PANEL_Y, W, PANEL_H, C_PANEL, r=12),
             rect("Leader Divider", 14, DIVIDER_Y, W - 28, LINE_W, C_LINE),
             row("L", LEADER_Y)]
    for i, slot in enumerate([-3, -2, -1, 0, 1, 2, 3]):
        items.append(row(slot, ROWS_Y + i * ROW_H))
    return layer("Relative", items)


# ---------- top bar ----------

def top_bar():
    y = TOP_Y
    xs = {}
    x = 4
    for label, w in TOP_CELLS:
        xs[label] = x
        x += w
    wide = block_w(TOP_CELLS)
    narrow = wide - dict(TOP_CELLS)["Left"]
    shift = dict(TOP_CELLS)["Left"]
    timed = "nfShowTimeLeft()"
    pick = lambda a, b: js(timed + " ? " + str(s(a)) + " : " + str(s(b)))

    items = [rect("Session_Bg", 0, y, wide, CHIP_H, C_PANEL, r=10, bind={"Width": pick(wide, narrow)})]
    items += [label_item("Session_SoF", xs["SoF"], y, 80, "SoF"),
              value_item("Session_SoF", xs["SoF"], y, 80, "2.4k", "nfSof()")]
    left_vis = {"Visible": js(timed)}
    items += [divider("Session_Div1", xs["Left"], y),
              label_item("Session_Left", xs["Left"], y, 100, "Left", bind=left_vis),
              value_item("Session_Left", xs["Left"], y, 100, "23:14", "nfTimeLeft()", extra=left_vis),
              divider("Session_Div2", xs["Lap"], y, bind=left_vis)]
    for label, w in [("Lap", 120), ("Pos", 120)]:
        move = {"Left": pick(xs[label], xs[label] - shift)}
        expr = "nfLapCounter()" if label == "Lap" else "nfPosText()"
        sample = "12 / ~30" if label == "Lap" else "P5 / 18"
        items.append(label_item("Session_" + label, xs[label], y, w, label, bind=move))
        items.append(value_item("Session_" + label, xs[label], y, w, sample, expr, extra=move))
    items.append(divider("Session_Div3", xs["Pos"], y, bind={"Left": pick(xs["Pos"] - 1, xs["Pos"] - shift - 1)}))

    inc_x = W - (INC_W + 8)
    inc = chip("Incidents", inc_x, y, [{"label": "Inc", "w": INC_W, "value": "nfIncText()", "sample": "4/17"}],
               bg_expr="nfIncBg(root)", outline_expr="nfIncOutline()")
    # Grows leftwards to fit long limits like 123/250.
    right = s(W)
    for item in inc["Childrens"]:
        b = item.setdefault("Bindings", {})
        if item["Name"].endswith(("_Bg", "_Outline1", "_Outline2")):
            b["Left"] = js("nfIncBlockLeft(%d)" % right)
            b["Width"] = js("nfIncBlockW()")
        else:
            b["Left"] = js("nfIncInnerLeft(%d)" % right)
            b["Width"] = js("nfIncInnerW()")

    corner_x = wide + GAP
    corner = text("Corner", corner_x, y, inc_x - GAP - corner_x, CHIP_H, "EAU ROUGE", 24, "#FFD5D9DE", align=1,
                  weight="Medium",
                  bind={"Text": js("nfCornerText(root)"), "TextColor": js("nfCornerColor(root)"),
                        "FontSize": js("nfCornerSize(root)"),
                        "Width": js("nfIncBlockLeft(%d) - %d" % (right, s(GAP) + s(corner_x)))})
    return layer("Top Bar", [layer("Session", items), corner, inc])


# ---------- bottom bars ----------

def wind_items(cx):
    y = BOTTOM_Y
    return [
        text("Wind_Arrow", cx + 12, y + VALUE_Y, 26, VALUE_H, "\u2191", VALUE_SIZE, C_TEXT, align=1, weight="SemiBold", rotation=0,
             bind={"Rotation": js("nfWindRotation()")}),
        text("Wind_Speed", cx + 38, y + VALUE_Y, 40, VALUE_H, "12", VALUE_SIZE, C_TEXT, align=0, weight="SemiBold", mono=True,
             bind={"Text": js("nfWindSpeed()")}),
    ]


def usage_items(cx):
    y = BOTTOM_Y
    return [
        text("Usage_Value", cx, y + VALUE_Y, 52, VALUE_H, "57", VALUE_SIZE, C_TEXT, align=2, weight="SemiBold", mono=True,
             bind={"Text": js("nfUsageText()"), "TextColor": js("nfUsageColor()")}),
        text("Usage_Pct", cx + 53, y + VALUE_Y + 6, 20, 22, "%", 15, C_TEXT, align=0, weight="SemiBold",
             bind={"Visible": js("nfUsagePctVisible()"), "TextColor": js("nfUsageColor()")}),
    ]


PIP_W, PIP_H, PIP_GAP = 7, 9, 3


def wet_pips(cx, w=110):
    y = BOTTOM_Y
    total = 6 * PIP_W + 5 * PIP_GAP
    x0 = s(cx) + (s(cx + w) - s(cx) - total) // 2
    top = s(y) + 24
    return [rect("Wet_Pip%d" % k, x0 + k * (PIP_W + PIP_GAP), top, PIP_W, PIP_H, "#388FA4BF", r=2, raw=True,
                 bind={"BackgroundColor": js("nfWetPipColor(%d)" % k), "Visible": js("nfWetPips()")})
            for k in range(6)]


def bottom_bar():
    y = BOTTOM_Y
    cond = chip("Conditions", 0, y, [
        {"label": "Track", "w": 76, "value": "nfTemp('DataCorePlugin.GameData.RoadTemperature')", "sample": "34\u00b0"},
        {"label": "Air", "w": 70, "value": "nfTemp('DataCorePlugin.GameData.AirTemperature')", "sample": "22\u00b0"},
        {"label": "Usage", "w": 86, "extra_items": usage_items,
         "label_bind": {"Text": "nfUsageLabel()", "TextColor": "nfUsageLabelColor()"}},
        {"label": "Wet", "w": 110, "value": "nfWet()", "sample": "Dry", "mono": False, "color_expr": "nfWetValueColor()",
         "fill_expr": "nfWetFill()", "label_bind": {"Text": "nfWetLabel()", "TextColor": "nfWetLabelColor()"},
         "extra_items": wet_pips},
        {"label": "Wind", "w": 84, "extra_items": wind_items},
    ])
    laps2_x = W - block_w(LAPS2_CELLS)
    laps1_x = laps2_x - GAP - block_w(LAPS1_CELLS)
    laps1 = chip("Lap Bests", laps1_x, y, [
        {"label": "Class best", "w": 124, "value": "nfClassBestText()", "sample": "1:41.88", "color": C_PURPLE},
        {"label": "Best", "w": 124, "value": "nfBestLap()", "sample": "1:42.31"},
    ])
    laps2 = chip("Lap Live", laps2_x, y, [
        {"label": "Current", "w": 124, "value": "nfCurrentLap()", "sample": "1:02.40"},
        {"label": "Delta", "w": 96, "value": "nfDeltaText()", "color_expr": "nfDeltaColor()", "sample": "-0.23"},
    ])
    bw = block_w(LAPS2_CELLS)
    laps2["Childrens"][0] = rect("Lap Live_Bg", laps2_x, LAP_Y, bw, CHIP_H + SEC_H, C_PANEL, r=10)
    laps2["Childrens"].append(sectors(laps2_x, bw))
    return layer("Bottom Bar", [cond, laps1, laps2])


def sectors(x, bw):
    # Fixed slots; the script positions and colours them in pixels for the track's sector count.
    y, h = s(SEC_Y), s(SEC_Y + SEC_BAR_H) - s(SEC_Y)
    segs = [rect("Sector%d" % i, s(x + SEC_IN), y, 4, h, "#993A424D", r=2, raw=True,
                 bind={"Left": js("nfSecLeft(root, %d)" % i), "Width": js("nfSecWidth(root, %d)" % i),
                       "BackgroundColor": js("nfSecColor(root, %d)" % i), "Visible": js("nfSecVisible(root, %d)" % i)})
            for i in range(NF_SECS)]
    return layer("Sectors", segs)


NF_SECS = 32  # matches NF_SECS in Niftyfish.js


def fuel_bar():
    # The fuel cells moved to their own overlay (_Niftyfi.sh Fuel); this row now holds only the car settings.
    y = FUEL_Y
    right = W
    items = [rect("Settings_Bg", right - (NF_SLOTS * SLOT_W + 8), y, NF_SLOTS * SLOT_W + 8, CHIP_H, C_PANEL, r=10,
                  bind={"Width": js("nfSetBlockWidth(root)"), "Left": js("nfSetBlockLeft(root, %d)" % s(right)),
                        "Visible": js("nfSettings(root).n > 0")})]
    for i in range(NF_SLOTS):
        x0 = right - (NF_SLOTS * SLOT_W + 8) + 4 + i * SLOT_W
        vis = js("nfSlotVisible(root, %d)" % i)
        left = lambda off: js("nfSlotLeft(root, %d, %d, %d)" % (i, s(right), s(off)))
        # Highlight (amber = just adjusted, yellow = ABS active) fills the slot top to bottom between the
        # dividers; the first/last slot runs out to the block's edge with its rounded corners. Exact pixels.
        sx, sy, sh, sw, pad, br = s(x0), s(y), s(y + CHIP_H) - s(y), s(SLOT_W), s(4), s(10)
        if i == 0:
            shapes = [("first", -pad, pad + sw - 1, (br, 0, 0, br)), ("both", -pad, sw + 2 * pad, br)]
        else:
            shapes = [("mid", 1, sw - 2, None), ("last", 1, sw - 1 + pad, (0, br, br, 0))]
        his = [rect("Slot%d_Hi_%s" % (i, kind), sx + off, sy, w, sh, CLEAR, r=rr, raw=True,
                    bind={"BackgroundColor": js("nfSlotBg(root, %d)" % i),
                          "Left": js("nfSlotLeft(root, %d, %d, %d)" % (i, s(right), off)),
                          "Visible": js("nfSlotHiVisible(root, %d, '%s')" % (i, kind))})
               for kind, off, w, rr in shapes]
        slot = his + [
            text("Slot%d_Label" % i, x0, y + LABEL_Y, SLOT_W, LABEL_H, "BB", LABEL_SIZE, C_BLOCK_LABEL, align=1,
                 weight=LABEL_WEIGHT,
                 bind={"Text": js("nfSlotLabel(root, %d)" % i), "TextColor": js("nfSlotLabelColor(root, %d)" % i),
                       "Left": left(0), "Visible": vis}),
            text("Slot%d_Value" % i, x0, y + VALUE_Y, SLOT_W, VALUE_H, "54.2", VALUE_SIZE, C_TEXT, align=1, weight="SemiBold", mono=True,
                 bind={"Text": js("nfSlotValue(root, %d)" % i), "TextColor": js("nfSlotValueColor(root, %d)" % i),
                       "Left": left(0), "Visible": vis}),
            # Thumb-wheel track: inside the highlight area (Slot_Hi), below the value, clear of the dividers.
            # Widths are exact pixels so the lit half is always exactly half the track.
            dict(rect("Slot%d_Track" % i, x0 + TRACK_IN, y + TRACK_Y, SLOT_W - 2 * TRACK_IN, TRACK_H, "#408FA4BF", r=1,
                      bind={"BackgroundColor": js("nfSlotTrackColor(root, %d)" % i), "Left": left(TRACK_IN),
                            "Visible": js("nfSlotTrackVisible(root, %d)" % i)}), Width=float(TRACK_PX)),
            dict(rect("Slot%d_TrackLit" % i, x0 + TRACK_IN, y + TRACK_Y, (SLOT_W - 2 * TRACK_IN) / 2, TRACK_H, C_WHEEL, r=1,
                      bind={"Left": js("nfSlotLitLeft(root, %d, %d, %d, %d)"
                                       % (i, s(right), s(TRACK_IN), s(TRACK_IN) + TRACK_PX // 2)),
                            "Visible": js("nfSlotTrackVisible(root, %d)" % i)}), Width=float(TRACK_PX // 2)),
        ]
        if i:
            slot.insert(0, dict(rect("Slot%d_Div" % i, x0 - 1, y + 12, LINE_W, CHIP_H - 24, C_LINE,
                                     bind={"Left": js("nfSlotLeft(root, %d, %d, %d)" % (i, s(right), -DIV_PX // 2)),
                                           "Visible": vis}), Width=float(DIV_PX)))
        items.append(layer("Slot %d" % i, slot))
    return layer("Settings Bar", [layer("Car Settings", items)])


NF_SLOTS = int((W - 8) // SLOT_W)  # as many slots as fit across the row (14); the block only grows as wide as the car needs
C_WHEEL = "#FF8FA4BF"  # light slate: settings on the thumb wheels
TRACK_IN = 7      # design units from the slot edge (the highlight is inset 2, so 5 inside it)
TRACK_Y = 51.3    # 2px track just above the highlight's bottom edge, below the value
TRACK_H = 2.85
TRACK_PX = s(SLOT_W) - 2 * s(TRACK_IN)  # 36px track, 18px lit half


# ---------- flag ----------

def flag():
    fx, fw, fh, sq, rad = s(FLAG_X), FLAG_PX_W, TARGET_H, FLAG_SQ, 7
    slide = {"Width": js("nfFlagWidth(root)"), "Visible": js("nfFlagVisible(root)")}
    bg = rect("Flag_Bg", fx, 0, fw, fh, "#FFFFD60A", r=rad, raw=True,
              bind=dict(slide, BackgroundColor=js("nfFlagColor(root)")))
    rows = round(fh / sq)
    edge = lambda r: round(r * fh / rows)  # rows stretch slightly so the chequers fill the height
    cols = fw // sq
    squares = []
    for rr in range(rows):
        for cc in range(cols):
            if (rr + cc) % 2:
                continue
            r = None
            if rr == 0 and cc == 0:
                r = (rad, 0, 0, 0)
            elif rr == 0 and cc == cols - 1:
                r = (0, rad, 0, 0)
            elif rr == rows - 1 and cc == 0:
                r = (0, 0, 0, rad)
            elif rr == rows - 1 and cc == cols - 1:
                r = (0, 0, rad, 0)
            squares.append(rect("Chk_%d_%d" % (rr, cc), fx + cc * sq, edge(rr), sq, edge(rr + 1) - edge(rr), "#FF0B0B0B", r=r, raw=True))
    debris = []
    for cc in range(0, cols, 2):
        r = (rad, 0, 0, rad) if cc == 0 else (0, rad, rad, 0) if cc == cols - 1 else None
        debris.append(rect("Debris_%d" % cc, fx + cc * sq, 0, sq, fh, "#FFE3262B", r=r, raw=True))
    ball = 34
    meat = [rect("Meatball", fx + (fw - ball) // 2, fh // 2 - ball // 2, ball, ball, "#FFFF7A00", r=ball // 2, raw=True)]
    return layer("Flag", [
        bg,
        layer("Flag Chequered", squares, visible="nfFlagPattern(root, 'chk')"),
        layer("Flag Debris", debris, visible="nfFlagPattern(root, 'debris')"),
        layer("Flag Meatball", meat, visible="nfFlagPattern(root, 'meat')"),
    ])


def build():
    root = layer("Niftyfi.sh Relative", [top_bar(), relative(), bottom_bar(), fuel_bar(), flag()],
                 visible="nfShow(root)", group=False)
    return {
        "DashboardDebugManager": {"_dashSettingsStores": {}},
        "Version": 2,
        "Id": "d3ad97d2-b86c-4571-bd12-d98b3af9efdc",
        "BaseHeight": TARGET_H,
        "BaseWidth": PX_W,
        "BackgroundColor": "#FF000000",
        "Screens": [{
            "RenderingSkip": 0, "Name": "Screen", "InGameScreen": True, "IdleScreen": True, "PitScreen": False,
            "ScreenId": "144361c3-d442-497c-a307-920f76639995", "AllowOverlays": True,
            "IsForegroundLayer": False, "IsOverlayLayer": False,
            "OverlayTriggerExpression": {"Expression": ""}, "ScreenEnabledExpression": {"Expression": ""},
            "OverlayMaxDuration": 0, "OverlayMinDuration": 0, "IsBackgroundLayer": False,
            "BackgroundColor": CLEAR, "Items": [root], "MinimumRefreshIntervalMS": 0.0,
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
            "Title": None, "Width": float(PX_W), "Height": float(TARGET_H), "DashboardVersion": "",
        },
        "ShowOnScreenControls": True, "IsOverlay": True, "EnableClickThroughOverlay": True,
        "EnableOnDashboardMessaging": True, "UseStrictJSIsolation": False, "UseStrictJSIsolationWarning": True,
    }


PX_W = s(FLAG_X) + FLAG_PX_W

if __name__ == "__main__":
    assert s(BASE_H) == TARGET_H, "scaled height %d != %d" % (s(BASE_H), TARGET_H)
    with open(os.path.join(DASH_DIR, "JavascriptExtensions", "Niftyfish.js"), encoding="utf-8") as f:
        src = f.read()
        assert "const NF_SLOTS = %d;" % NF_SLOTS in src, "set NF_SLOTS = %d in Niftyfish.js too" % NF_SLOTS
        assert "const NF_SECS = %d;" % NF_SECS in src, "set NF_SECS = %d in Niftyfish.js too" % NF_SECS
    dash = build()
    with open(OUT, "w", encoding="utf-8") as f:
        json.dump(dash, f, ensure_ascii=True, separators=(",", ":"))
    with open(LAYOUT_JS, "w", encoding="utf-8") as f:
        f.write("// Written by the layout script: pixel sizes the helpers need to match the dashboard.\n")
        f.write("const NF_LAYOUT = %s;\n" % json.dumps({
            "slotW": s(SLOT_W), "blockPad": s(4), "flagW": FLAG_PX_W,
            "corner": [fs(24), fs(21), fs(18)],
            "incMinW": s(INC_W + 8), "incCharW": fs(MONO[VALUE_SIZE][0]), "incPad": s(28),
            "secX": s(W - block_w(LAPS2_CELLS) + SEC_IN), "secW": s(W - SEC_IN) - s(W - block_w(LAPS2_CELLS) + SEC_IN),
            "secGap": s(SEC_GAP)}))

    def count(items):
        return sum(1 + count(i.get("Childrens", [])) for i in items)

    print("wrote", OUT)
    print("wrote", LAYOUT_JS)
    print("size %dx%d (scale %.3f, name column %dpx), %d elements"
          % (PX_W, TARGET_H, K, s(NAME_W), count(dash["Screens"][0]["Items"])))
