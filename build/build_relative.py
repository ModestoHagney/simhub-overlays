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



# ---------- layout (design units; the dashboard is written at TARGET_H px high) ----------
# One panel: top bar, the middle (relative, lone quali board or your laps), then the bottom row (conditions,
# laps, current/delta). Its bottom edge sits on the overlay's bottom edge; the test drive panel is shorter.
W = 942
BASE_H = 560                    # overlay height, unchanged so the overlay keeps its place and size on screen
PANEL_H = 474                   # relative, lone quali
TD_PANEL_H = 354                # test drive: 5 lap rows
TOP_BIG = BASE_H - PANEL_H      # 86
TOP_TD = BASE_H - TD_PANEL_H    # 206
HEAD_H = 50                     # top bar, line underneath
CELL_PAD, CELL_GAP = 14, 8      # top bar cells: label then value on one line
HEAD_LABEL, HEAD_VALUE = 17, 22
ROW_H = 40
HDIV_Y = 480                    # line above the bottom row
SEC_Y = 487                     # sector strip above Current / Delta
SEC_BAR_H = 8
CELLS_Y = 498                   # bottom row cells (label y+4, value y+24)
CHIP_H = 58.25
SEC_IN = 10
SEC_GAP = 3
NF_SECS = 32                    # matches NF_SECS in Niftyfish.js
# Bottom row: natural widths, the spare width shared out evenly (Current / Delta share one share).
COND_CELLS = [("Track", 76), ("Air", 70), ("Usage", 86), ("Wet", 110), ("Wind", 84)]
LAPS1_CELLS = [("Class best", 124), ("Best", 124)]
LAPS2_CELLS = [("Current", 124), ("Delta", 96)]
INNER_X, INNER_W = 4, W - 8
_spare = (INNER_W - sum(w for _, w in COND_CELLS + LAPS1_CELLS + LAPS2_CELLS)) / 8
COND_CELLS = [(k, w + _spare) for k, w in COND_CELLS]
LAPS1_CELLS = [(k, w + _spare) for k, w in LAPS1_CELLS]
LAPS2_CELLS = [(k, w + _spare / 2) for k, w in LAPS2_CELLS]
FLAG_X = W + 8
K = 400 / 570  # scale set when the user ran the overlay 400px high; keep it fixed
FLAG_SQ = 10
FLAG_PX_W = 5 * FLAG_SQ
LAYOUT_JS = os.path.join(DASH_DIR, "JavascriptExtensions", "NiftyfishLayout.js")
FONT_DIR = os.path.join(DASH_DIR, "_SHFonts")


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

# Test drive lap rows: lap, time, sector chips, delta, incidents (gap 14, 14 in from the row's edges).
TD_COLS = {"no": (20, 44), "time": (78, 110), "chips": (202, 532), "delta": (748, 100), "inc": (862, 60)}
CHIP_H_TD, CHIP_FONT, CHIP_TEXT_PAD = 26, 16, 12

MONO = {17: (10.0, 5.5), 21: (12.5, 6.5), 22: (13.2, 7.0), 24: (14.4, 7.7), 25: (15.0, 8.0)}
VALUE_SIZE = 25  # block values (~17.5px once scaled)


def text_w(t, size, weight="Medium"):
    """Width of text in Chakra Petch, in the same units as size."""
    from PIL import ImageFont
    return ImageFont.truetype(os.path.join(FONT_DIR, "ChakraPetch-%s.ttf" % weight), 200).getlength(t) * size / 200


def mono_w(t, size):
    cw, sw = MONO[size]
    return sum(sw if c in ":. " else cw for c in t)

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



# ---------- relative rows ----------

def row(slot, y, prefix=""):
    sl = "'L'" if slot == "L" else str(slot)
    me = slot == 0
    tag = prefix + ("Leader" if slot == "L" else ("You" if me else ("Ahead" if slot < 0 else "Behind") + str(abs(slot))))
    a = "root, " + sl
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




LINE_W = 2  # 1px lines vanish when the overlay is scaled down
DIV_PX = 2  # exact divider width: scaling + rounding otherwise gives a mix of 1px and 2px lines


def divider(name, x, y, h=CHIP_H - 24, bind=None, top=12):
    item = rect(name, x - 1, y + top, LINE_W, h, C_LINE, bind=bind)
    item.update({"Left": float(s(x) - DIV_PX // 2), "Width": float(DIV_PX)})
    return item


def hline(name, y, x0=14, x1=W - 14):
    item = rect(name, x0, y, x1 - x0, LINE_W, C_LINE)
    item.update({"Top": float(s(y)), "Height": float(DIV_PX)})
    return item


# ---------- panel ----------

def panel():
    # Exact pixels: the top moves to the test drive height.
    top = "nfPanelTop()"
    return rect("Panel", 0, TOP_BIG, W, PANEL_H, C_PANEL, r=12,
                bind={"Top": js(top), "Height": js("nfPanelH()")})


# ---------- top bar (inside the panel) ----------

def head_cell(tag, x, y, label, expr, sample, bind_left=None, vis=None):
    """Label then value on one line. Returns (items, width)."""
    lw = text_w(label, HEAD_LABEL)
    vw = mono_w(sample, HEAD_VALUE) + 4
    w = CELL_PAD + lw + CELL_GAP + vw + CELL_PAD
    extra = {}
    if vis:
        extra["Visible"] = js(vis)
    lb, vb = dict(extra), dict(extra)
    if bind_left:
        lb["Left"] = js(bind_left(CELL_PAD))
        vb["Left"] = js(bind_left(CELL_PAD + lw + CELL_GAP))
    vb["Text"] = js(expr)
    items = [text(tag + "_Label", x + CELL_PAD, y + 2, lw + 2, HEAD_H, label, HEAD_LABEL, C_BLOCK_LABEL,
                  weight=LABEL_WEIGHT, bind=lb or None),
             text(tag + "_Value", x + CELL_PAD + lw + CELL_GAP, y, vw, HEAD_H, sample, HEAD_VALUE, C_TEXT,
                  weight="SemiBold", mono=True, bind=vb)]
    return items, w


HEAD_DIV_TOP, HEAD_DIV_H = 12, HEAD_H - 24
HEAD_RIGHT = W - 10
INC_LAP_SAMPLE = "12x"


def head(kind, y, cells):
    """cells: [(label, expr, sample, visible_expr or None)]. A cell with a visible expression shifts the cells after
    it left while it's hidden (Left in a lap race)."""
    items, x, shifts = [], 10, []
    for i, (label, expr, sample, vis) in enumerate(cells):
        tag = "Head%s_%s" % (kind, label.replace(" ", ""))
        shift = " + ".join("(%s ? 0 : %d)" % (v, s(w)) for v, w in shifts)
        bind_left = (lambda off, x=x, shift=shift: "%d - (%s)" % (s(x + off), shift)) if shift else None
        cell, w = head_cell(tag, x, y, label, expr, sample, bind_left, vis)
        if i:
            div_vis = vis
            dbind = {}
            if shift:
                dbind["Left"] = js("%d - (%s)" % (s(x) - DIV_PX // 2, shift))
            if div_vis:
                dbind["Visible"] = js(div_vis)
            items.append(divider(tag + "_Div", x, y, HEAD_DIV_H, bind=dbind or None, top=HEAD_DIV_TOP))
        items += cell
        if vis:
            shifts.append((vis, w))
        x += w
    # Corner name between the left cells and the Inc cell(s).
    shift = " + ".join("(%s ? 0 : %d)" % (v, s(w)) for v, w in shifts) or "0"
    right = s(HEAD_RIGHT)
    items.append(text("Head%s_Corner" % kind, x, y, HEAD_RIGHT - x, HEAD_H, "EAU ROUGE", 20, "#FFD5D9DE", align=1,
                      weight="Medium",
                      bind={"Text": js("nfCornerText(root)"), "TextColor": js("nfCornerColor(root)"),
                            "FontSize": js("nfCornerSize(root)"), "Left": js("%d - (%s)" % (s(x), shift)),
                            "Width": js("nfHeadRightLeft(%d) - %d + (%s)" % (right, s(x), shift))}))
    items += inc_cells(kind, y, kind == "Test")
    return layer("Head " + kind, items)


def inc_cells(kind, y, with_lap):
    right = s(HEAD_RIGHT)
    lw = text_w("Inc", HEAD_LABEL)
    tag = "Head%s_Inc" % kind
    cell_left = "nfIncCellLeft(%d)" % right
    # Fill (3s after a new incident) and outline (75% of the limit), between the panel's lines.
    y0, y1 = s(y + 5), s(y + HEAD_H - 5)
    box = lambda name, bg, border_expr=None, bind=None: dict(
        rect(name, 0, 0, 10, 10, bg, r=8, border=(4, CLEAR) if border_expr else None, bind=bind,
             border_expr=border_expr), Top=float(y0), Height=float(y1 - y0))
    sized = lambda: {"Left": js(cell_left), "Width": js("nfIncCellW()")}
    items = [box(tag + "_Fill", CLEAR, bind=dict(sized(), BackgroundColor=js("nfIncBg(root)")))]
    for k in (1, 2):
        items.append(box(tag + "_Outline%d" % k, CLEAR, border_expr="nfIncOutline()", bind=sized()))
    items += [
        divider(tag + "_Div", 0, y, HEAD_DIV_H, top=HEAD_DIV_TOP, bind={"Left": js("%s - %d" % (cell_left, DIV_PX // 2))}),
        text(tag + "_Label", 0, y + 2, lw + 2, HEAD_H, "Inc", HEAD_LABEL, C_BLOCK_LABEL, weight=LABEL_WEIGHT,
             bind={"Left": js("%s + %d" % (cell_left, s(CELL_PAD)))}),
        text(tag + "_Value", 0, y, 60, HEAD_H, "4/17", HEAD_VALUE, C_TEXT, weight="SemiBold", mono=True,
             bind={"Text": js("nfIncText()"), "Left": js("%s + %d" % (cell_left, s(CELL_PAD + lw + CELL_GAP))),
                   "Width": js("nfIncCellW() - %d" % s(CELL_PAD + lw + CELL_GAP))}),
    ]
    if with_lap:
        ll = text_w("Inc lap", HEAD_LABEL)
        lap_left = "nfIncLapLeft(%d)" % right
        items += [
            divider(tag + "Lap_Div", 0, y, HEAD_DIV_H, top=HEAD_DIV_TOP, bind={"Left": js("%s - %d" % (lap_left, DIV_PX // 2))}),
            text(tag + "Lap_Label", 0, y + 2, ll + 2, HEAD_H, "Inc lap", HEAD_LABEL, C_BLOCK_LABEL, weight=LABEL_WEIGHT,
                 bind={"Left": js("%s + %d" % (lap_left, s(CELL_PAD)))}),
            text(tag + "Lap_Value", 0, y, mono_w(INC_LAP_SAMPLE, HEAD_VALUE) + 4, HEAD_H, "0", HEAD_VALUE, C_TEXT,
                 weight="SemiBold", mono=True,
                 bind={"Text": js("nfIncThisLap(root)"), "Left": js("%s + %d" % (lap_left, s(CELL_PAD + ll + CELL_GAP)))}),
        ]
    return items


def inc_lap_w():
    return CELL_PAD + text_w("Inc lap", HEAD_LABEL) + CELL_GAP + mono_w(INC_LAP_SAMPLE, HEAD_VALUE) + 4 + CELL_PAD


def heads():
    left = ("Left", "nfTimeLeft()", "1:23:14")
    pos = ("Pos", "nfPosText()", "P12 / 40")
    sof = ("SoF", "nfSof()", "2.4k")
    return [
        layer("Top Race", [head("Race", TOP_BIG, [sof + (None,), left + ("nfShowTimeLeft()",),
                                                  ("Lap", "nfLapCounter()", "12 / ~30", None), pos + (None,)])],
              visible="nfModeIs('race')"),
        layer("Top Other", [head("Other", TOP_BIG, [sof + (None,), left + (None,), pos + (None,)])],
              visible="nfModeIs('other')"),
        layer("Top Lone", [head("Lone", TOP_BIG, [pos + (None,), left + (None,)])], visible="nfModeIs('lone')"),
        layer("Top Test", [head("Test", TOP_TD, [("Laps", "nfTestLaps()", "118", None),
                                                 ("Time", "nfTestTime()", "1:42:10", None)])],
              visible="nfModeIs('test')"),
    ]


# ---------- middles ----------

def relative_rows():
    y = TOP_BIG + 55
    items = [row("L", y), hline("Leader Divider", TOP_BIG + 101)]
    for i, slot in enumerate([-3, -2, -1, 0, 1, 2, 3]):
        items.append(row(slot, TOP_BIG + 108 + i * ROW_H))
    return layer("Relative", items, visible="nfModeIs('race') || nfModeIs('other')")


def lone_rows():
    # P1, then the five around you spaced evenly between the lines, then your last lap.
    items = [row("L", TOP_BIG + 55, "Lone"), hline("Lone Divider1", TOP_BIG + 101)]
    gap = (227 - 5 * ROW_H) / 6
    for i, slot in enumerate([-2, -1, 0, 1, 2]):
        items.append(row(slot, TOP_BIG + 108 + gap + i * (ROW_H + gap), "Lone"))
    y = TOP_BIG + 348
    items += [hline("Lone Divider2", TOP_BIG + 341),
              text("Lone_LastLabel", COLS["number"][0], y, COLS["number"][1], ROW_H, "Last", 21, C_LABEL),
              text("Lone_LastName", COLS["name"][0], y, COLS["name"][1], ROW_H, "Your last lap", 21, "#FFD5D9DE"),
              text("Lone_LastLap", COLS["lap"][0], y, COLS["lap"][1], ROW_H, "1:42.74", 21, C_TEXT, align=2,
                   weight="SemiBold", mono=True, bind={"Text": js("nfLoneLastText()")}),
              text("Lone_LastGap", COLS["gap"][0], y, COLS["gap"][1], ROW_H, "+0.43", 21, "#FFFF6B5E", align=2, mono=True,
                   bind={"Text": js("nfLoneLastGap()"), "TextColor": js("nfLoneLastGapColor()")})]
    return layer("Lone Quali", items, visible="nfModeIs('lone')")


def td_row(r, y, best=False):
    a = "root, " + ("'%s'" % r if isinstance(r, str) else str(r))
    tag = "Lap_" + str(r).capitalize()
    c = TD_COLS
    items = []
    if best:
        items.append(rect(tag + "_Highlight", 6, y, W - 12, ROW_H, C_ME, r=7, bind={"Visible": js("nfTdLap(%s) != null" % a)}))
    items += [
        text(tag + "_No", c["no"][0], y, c["no"][1], ROW_H, "18", 21, C_LABEL, mono=True, bind={"Text": js("nfTdLapNo(%s)" % a)}),
        text(tag + "_Time", c["time"][0], y, c["time"][1], ROW_H, "1:42.61", 21, C_TEXT, weight="SemiBold", mono=True,
             bind={"Text": js("nfTdTime(%s)" % a), "TextColor": js("nfTdTimeColor(%s)" % a)}),
        text(tag + "_Delta", c["delta"][0], y, c["delta"][1], ROW_H, "+0.30", 21, C_TEXT, align=2, mono=True,
             bind={"Text": js("nfTdDelta(%s)" % a), "TextColor": js("nfTdDeltaColor(%s)" % a)}),
        text(tag + "_Inc", c["inc"][0], y, c["inc"][1], ROW_H, "0", 17, C_LABEL, align=1, mono=True,
             bind={"Text": js("nfTdInc(%s)" % a), "TextColor": js("nfTdIncColor(%s)" % a)}),
    ]
    cy, ch = s(y + (ROW_H - CHIP_H_TD) / 2), s(CHIP_H_TD)
    for i in range(NF_SECS):
        chip = text(tag + "_Chip%d" % i, c["chips"][0], 0, 40, 10, "38.92", CHIP_FONT, C_DARK, align=1, weight="SemiBold",
                    bg="#FF3DDC84", r=5,
                    bind={"Left": js("nfTdChipLeft(root, %d)" % i), "Width": js("nfTdChipW(root)"),
                          "BackgroundColor": js("nfTdChipColor(%s, %d)" % (a, i)), "Text": js("nfTdChipText(%s, %d)" % (a, i)),
                          "Visible": js("nfTdChipVisible(%s, %d)" % (a, i))})
        chip.update({"Top": float(cy), "Height": float(ch)})
        items.append(chip)
    return layer("Lap " + str(r), items)


def td_rows():
    t = TOP_TD
    items = [td_row("cur", t + 55), hline("Lap Divider1", t + 98)]
    for i in range(3):
        items.append(td_row(i, t + 102 + i * ROW_H))
    items += [hline("Lap Divider2", t + 225), td_row("best", t + 228, best=True)]
    return layer("Test Drive", items, visible="nfModeIs('test')")


# ---------- bottom row ----------

def cell_label(tag, x, w, label, bind=None):
    return text(tag + "_Label", x, CELLS_Y + LABEL_Y, w, LABEL_H, label, LABEL_SIZE, C_BLOCK_LABEL, align=1,
                weight=LABEL_WEIGHT, bind=bind)


def cell_value(tag, x, w, sample, expr, color=C_TEXT, color_expr=None, mono=True, vis=None):
    bind = {"Text": js(expr)}
    if color_expr:
        bind["TextColor"] = js(color_expr)
    if vis:
        bind["Visible"] = js(vis)
    return text(tag + "_Value", x, CELLS_Y + VALUE_Y, w, VALUE_H, sample, VALUE_SIZE, color, align=1, weight="SemiBold",
                bind=bind, mono=mono)


def wind_items(cx, w):
    y = CELLS_Y
    x0 = cx + (w - 56) / 2   # arrow (26) and a two-digit speed (30), centred
    return [
        text("Wind_Arrow", x0, y + VALUE_Y, 26, VALUE_H, "\u2191", VALUE_SIZE, C_TEXT, align=1, weight="SemiBold", rotation=0,
             bind={"Rotation": js("nfWindRotation()")}),
        text("Wind_Speed", x0 + 26, y + VALUE_Y, 40, VALUE_H, "12", VALUE_SIZE, C_TEXT, align=0, weight="SemiBold", mono=True,
             bind={"Text": js("nfWindSpeed()")}),
    ]


def usage_items(cx, w):
    y = CELLS_Y
    x0 = cx + (w - 86) / 2
    return [
        text("Usage_Value", x0, y + VALUE_Y, 52, VALUE_H, "57", VALUE_SIZE, C_TEXT, align=2, weight="SemiBold", mono=True,
             bind={"Text": js("nfUsageText()"), "TextColor": js("nfUsageColor()")}),
        text("Usage_Pct", x0 + 53, y + VALUE_Y + 6, 20, 22, "%", 15, C_TEXT, align=0, weight="SemiBold",
             bind={"Visible": js("nfUsagePctVisible()"), "TextColor": js("nfUsageColor()")}),
    ]


PIP_W, PIP_H, PIP_GAP = 12, 16, 3   # design units: six fill 87 of the Wet cell's 90 inside its padding


def wet_pips(cx, w):
    pw, ph, pg = s(PIP_W), s(PIP_H), s(PIP_GAP)
    total = 6 * pw + 5 * pg
    x0 = s(cx) + (s(cx + w) - s(cx) - total) // 2
    top = s(CELLS_Y + VALUE_Y + VALUE_H / 2) - ph // 2
    return [rect("Wet_Pip%d" % k, x0 + k * (pw + pg), top, pw, ph, "#388FA4BF", r=2, raw=True,
                 bind={"BackgroundColor": js("nfWetPipColor(%d)" % k), "Visible": js("nfWetPips()")})
            for k in range(6)]


def bottom_row():
    y = CELLS_Y
    items = [hline("Bottom Divider", HDIV_Y)]
    x = INNER_X
    xs = {}
    for k, w in COND_CELLS + LAPS1_CELLS + LAPS2_CELLS:
        xs[k] = (x, w)
        x += w
    for i, (k, (cx, w)) in enumerate(xs.items()):
        tag = "Bottom_" + k.replace(" ", "")
        if k == "Class best":
            # Tall divider: from the line above down to the bottom of the other dividers.
            items.append(divider(tag + "_Div", cx, HDIV_Y, CELLS_Y + CHIP_H - 12 - HDIV_Y, top=0))
        elif i:
            items.append(divider(tag + "_Div", cx, y))
        if k == "Wet":
            fx0, fx1 = s(cx) + DIV_PX // 2, s(cx + w) - DIV_PX // 2
            fy0, fy1 = s(HDIV_Y) + DIV_PX, s(BASE_H)
            items.append(dict(rect(tag + "_Fill", cx, y, w, CHIP_H, CLEAR, bind={"BackgroundColor": js("nfWetFill()")}),
                              Left=float(fx0), Width=float(fx1 - fx0), Top=float(fy0), Height=float(fy1 - fy0)))
            items.append(cell_label(tag, cx, w, "Wet", bind={"Text": js("nfWetLabel()"), "TextColor": js("nfWetLabelColor()")}))
            items.append(cell_value(tag, cx, w, "Dry", "nfWet()", color_expr="nfWetValueColor()", mono=False))
            items += wet_pips(cx, w)
        elif k == "Usage":
            items.append(cell_label(tag, cx, w, "Usage", bind={"Text": js("nfUsageLabel()"), "TextColor": js("nfUsageLabelColor()")}))
            items += usage_items(cx, w)
        elif k == "Wind":
            items.append(cell_label(tag, cx, w, "Wind"))
            items += wind_items(cx, w)
        elif k == "Class best":
            items.append(cell_label(tag, cx, w, "Class best", bind={"Text": js("nfLaps1Label()")}))
            items.append(cell_value(tag, cx, w, "1:41.88", "nfLaps1Text(root)", color=C_PURPLE))
        else:
            expr, sample, extra = {
                "Track": ("nfTemp('DataCorePlugin.GameData.RoadTemperature')", "34\u00b0", {}),
                "Air": ("nfTemp('DataCorePlugin.GameData.AirTemperature')", "22\u00b0", {}),
                "Best": ("nfBestLap()", "1:42.31", {}),
                "Current": ("nfCurrentLap()", "1:02.40", {}),
                "Delta": ("nfDeltaText()", "-0.23", {"color_expr": "nfDeltaColor()"}),
            }[k]
            # Delta is to your last lap, not your best (the test drive's current row has the delta to your best).
            items.append(cell_label(tag, cx, w, "vs Last" if k == "Delta" else k))
            items.append(cell_value(tag, cx, w, sample, expr, **extra))
    cx, _ = xs["Current"]
    sec_x = cx + SEC_IN
    sec_w = W - 4 - SEC_IN - sec_x
    items.append(layer("Sectors", sectors(sec_x), visible="!nfIsTest()"))
    return layer("Bottom Row", items), sec_x, sec_w


def sectors(x):
    # Fixed slots; the script positions and colours them in pixels for the track's sector count.
    y, h = s(SEC_Y), s(SEC_Y + SEC_BAR_H) - s(SEC_Y)
    return [rect("Sector%d" % i, s(x), y, 4, h, "#993A424D", r=2, raw=True,
                 bind={"Left": js("nfSecLeft(root, %d)" % i), "Width": js("nfSecWidth(root, %d)" % i),
                       "BackgroundColor": js("nfSecColor(root, %d)" % i), "Visible": js("nfSecVisible(root, %d)" % i)})
            for i in range(NF_SECS)]


# ---------- flag ----------

def flag():
    # Drawn for the tall panel; in test drive the background starts lower and the squares above it hide.
    fx, fw, sq, rad = s(FLAG_X), FLAG_PX_W, FLAG_SQ, 7
    y0, fh = s(TOP_BIG), TARGET_H - s(TOP_BIG)
    slide = {"Width": js("nfFlagWidth(root)"), "Visible": js("nfFlagVisible(root)")}
    bg = rect("Flag_Bg", fx, y0, fw, fh, "#FFFFD60A", r=rad, raw=True,
              bind=dict(slide, BackgroundColor=js("nfFlagColor(root)"), Top=js("nfPanelTop()"), Height=js("nfPanelH()")))
    rows = round(fh / sq)
    edge = lambda r: y0 + round(r * fh / rows)  # rows stretch slightly so the chequers fill the height
    cols = fw // sq
    squares = []
    for rr in range(rows):
        for cc in range(cols):
            if (rr + cc) % 2:
                continue
            r = None
            if rr == rows - 1 and cc == 0:
                r = (0, 0, 0, rad)
            elif rr == rows - 1 and cc == cols - 1:
                r = (0, 0, rad, 0)
            squares.append(rect("Chk_%d_%d" % (rr, cc), fx + cc * sq, edge(rr), sq, edge(rr + 1) - edge(rr), "#FF0B0B0B",
                                r=r, raw=True, bind={"Visible": js("nfFlagRowOn(%d)" % edge(rr))}))
    debris = []
    for cc in range(0, cols, 2):
        r = (rad, 0, 0, rad) if cc == 0 else (0, rad, rad, 0) if cc == cols - 1 else None
        debris.append(rect("Debris_%d" % cc, fx + cc * sq, y0, sq, fh, "#FFE3262B", r=r, raw=True,
                           bind={"Top": js("nfPanelTop()"), "Height": js("nfPanelH()")}))
    ball = 34
    meat = [rect("Meatball", fx + (fw - ball) // 2, y0 + fh // 2 - ball // 2, ball, ball, "#FFFF7A00", r=ball // 2, raw=True,
                 bind={"Top": js("nfPanelTop() + Math.round(nfPanelH() / 2) - %d" % (ball // 2))})]
    return layer("Flag", [
        bg,
        layer("Flag Chequered", squares, visible="nfFlagPattern(root, 'chk')"),
        layer("Flag Debris", debris, visible="nfFlagPattern(root, 'debris')"),
        layer("Flag Meatball", meat, visible="nfFlagPattern(root, 'meat')"),
    ])


def build():
    bottom, sec_x, sec_w = bottom_row()
    root = layer("Niftyfi.sh Relative", [panel()] + heads() + [relative_rows(), lone_rows(), td_rows(), bottom, flag()],
                 visible="nfShow(root)", group=False)
    dash = {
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
    return dash, sec_x, sec_w


PX_W = s(FLAG_X) + FLAG_PX_W

if __name__ == "__main__":
    with open(os.path.join(DASH_DIR, "JavascriptExtensions", "Niftyfish.js"), encoding="utf-8") as f:
        assert "const NF_SECS = %d;" % NF_SECS in f.read(), "set NF_SECS = %d in Niftyfish.js too" % NF_SECS
    dash, sec_x, sec_w = build()
    with open(OUT, "w", encoding="utf-8") as f:
        json.dump(dash, f, ensure_ascii=True, separators=(",", ":"))
    chip_px = fs(CHIP_FONT)
    with open(LAYOUT_JS, "w", encoding="utf-8") as f:
        f.write("// Written by the layout script: pixel sizes the helpers need to match the dashboard.\n")
        f.write("const NF_LAYOUT = %s;\n" % json.dumps({
            "flagW": FLAG_PX_W, "corner": [fs(20), fs(18), fs(16)],
            "incLabW": s(CELL_PAD + text_w("Inc", HEAD_LABEL) + CELL_GAP), "incCharW": fs(MONO[HEAD_VALUE][0]),
            "incPad": s(CELL_PAD + 4), "incLapW": s(inc_lap_w()),
            "secX": s(sec_x), "secW": s(sec_x + sec_w) - s(sec_x), "secGap": s(SEC_GAP),
            "chipsX": s(TD_COLS["chips"][0]), "chipsW": s(sum(TD_COLS["chips"])) - s(TD_COLS["chips"][0]),
            "chipGap": 2, "chipMax": s(72),
            # A time shows in its chip when the chip is at least this wide (text plus padding), in pixels.
            "chipShort": round(text_w("38.92", chip_px, "SemiBold") + CHIP_TEXT_PAD * K, 1),
            "chipLong": round(text_w("1:02.31", chip_px, "SemiBold") + CHIP_TEXT_PAD * K, 1),
            "topBig": s(TOP_BIG), "topTest": s(TOP_TD), "bottom": TARGET_H}))

    def count(items):
        return sum(1 + count(i.get("Childrens", [])) for i in items)

    print("wrote", OUT)
    print("wrote", LAYOUT_JS)
    print("size %dx%d (scale %.3f, name column %dpx), %d elements"
          % (PX_W, TARGET_H, K, s(NAME_W), count(dash["Screens"][0]["Items"])))
