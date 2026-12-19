import json
import os

# Settings row (Modes folder): the car's in-car settings, which one each thumb wheel is on (orange bar on
# that edge), and an orange cell on the left when the Mode Switch lists need fixing.
# Laid out in exact pixels (no scaling). The block hugs the right edge; positions are bound in NiftyfishModes.js.
REPO = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
DASH_DIR = os.path.join(REPO, "_Niftyfi.sh Modes")
OUT = os.path.join(DASH_DIR, "_Niftyfi.sh Modes.djson")
NS = "SimHub.Plugins.OutputPlugins.GraphicalDash.Models."
FONT = "Chakra Petch"
CLEAR = "#00000000"
INK = "#FF15181C"
INK_SUB = "#B815181C"
TEXT = "#FFE6E8EB"
LABEL_C = "#FF8A939E"
PANEL = "#D90F1318"
ORANGE_FILL = "#D9FF8C00"
ORANGE_BAR = "#FFFF8C00"
SEL = "#F028384A"
DIVIDER = "#FF2A313A"

W = 661            # same width as the relative without its flag area (s(W) in build_relative.py)
H = 41
TOP = 50           # blank, see-through strip above the row: something to grab when the row sits under the taskbar
R = 7
PAD = 3            # block padding either side of the cells
CELL_W = 60
MAX_CELLS = 10     # must match NM_MAX_CELLS in NiftyfishModes.js
FILL_MIN = 96      # orange cell, grows with its text
DIV_PX = 2
DASH_ID = 100      # must match NM_DASH_ID in NiftyfishModes.js
DASH_CELLS = 2     # Dash, Dash 2
BAR_W = 3
BAR_IN = 4         # bar inset from the cell edge (1 px gap + 3)
BAR_Y = 7
LABEL = 11.9
VALUE = 17.5


def js(expr):
    return {"Formula": {"JSExt": 1, "Interpreter": 1, "Expression": "return " + expr + ";"}, "Mode": 2}


def common(name, x, y, w, h):
    return {"Height": float(h), "Left": float(x), "Top": float(y + TOP), "Visible": True, "BlinkPhasisInverted": False,
            "Width": float(w), "Name": name, "RenderingSkip": 0, "MinimumRefreshIntervalMS": 0.0}


def rect(name, x, y, w, h, bg, r=0, bind=None):
    item = {"$type": NS + "RectangleItem, SimHub.Plugins", "IsRectangleItem": True, "BackgroundColor": bg}
    style = {"BorderColor": CLEAR}
    if r:
        style.update({"RadiusTopLeft": r, "RadiusTopRight": r, "RadiusBottomRight": r, "RadiusBottomLeft": r})
    item["BorderStyle"] = style
    item.update(common(name, x, y, w, h))
    if bind:
        item["Bindings"] = {k: js(v) for k, v in bind.items() if v is not None}
    return item


def text(name, x, y, w, h, sample, size, color, weight="Medium", bind=None):
    item = {"$type": NS + "TextItem, SimHub.Plugins", "IsTextItem": True, "Font": FONT, "FontWeight": weight,
            "FontSize": size, "Text": sample, "TextColor": color, "HorizontalAlignment": 1, "VerticalAlignment": 1,
            "BackgroundColor": CLEAR, "BorderStyle": {"BorderColor": CLEAR}}
    item.update(common(name, x, y, w, h))
    if bind:
        item["Bindings"] = {k: js(v) for k, v in bind.items() if v is not None}
    return item


def layer(name, children, visible=None):
    item = {"$type": NS + "Layer, SimHub.Plugins", "Group": True, "Repetitions": 0, "Childrens": children,
            "Visible": True, "BlinkPhasisInverted": False, "Name": name, "RenderingSkip": 0,
            "MinimumRefreshIntervalMS": 0.0}
    if visible:
        item["Bindings"] = {"Visible": js(visible)}
    return item


def cell(i, dash=False):
    # Row cells move with the car's setting count; dash cells sit still on the left edge.
    if dash:
        x0 = PAD + (i - DASH_ID) * CELL_W
        left = lambda off: None
    else:
        x0 = W - PAD - (MAX_CELLS - i) * CELL_W
        left = lambda off: "nmCellLeft(root, %d, %d, %d, %d, %d)" % (i, W, CELL_W, PAD, off)
    items = [
        rect("Cell%d_Div" % i, x0 - 1, 8, DIV_PX, H - 16, DIVIDER,
             bind={"Left": left(-1), "Visible": "nmDivOn(root, %d)" % i}),
        rect("Cell%d_Bg" % i, x0 + 1, 0, CELL_W - 2, H, SEL,
             bind={"Left": left(1), "BackgroundColor": "nmCellBg(root, %d)" % i, "Visible": "nmCellBgOn(root, %d)" % i}),
        rect("Cell%d_BarL" % i, x0 + BAR_IN, BAR_Y, BAR_W, H - 2 * BAR_Y, ORANGE_BAR, r=2,
             bind={"Left": left(BAR_IN), "Visible": "nmBarL(root, %d)" % i}),
        rect("Cell%d_BarR" % i, x0 + CELL_W - BAR_IN - BAR_W, BAR_Y, BAR_W, H - 2 * BAR_Y, ORANGE_BAR, r=2,
             bind={"Left": left(CELL_W - BAR_IN - BAR_W), "Visible": "nmBarR(root, %d)" % i}),
        text("Cell%d_Label" % i, x0, 3, CELL_W, 14, "BB", LABEL, LABEL_C,
             bind={"Text": "nmCellLabel(root, %d)" % i, "TextColor": "nmCellLabelColor(root, %d)" % i, "Left": left(0)}),
        text("Cell%d_Value" % i, x0, 17, CELL_W, 21, "48.3", VALUE, TEXT, weight="SemiBold",
             bind={"Text": "nmCellValue(root, %d)" % i, "TextColor": "nmCellValueColor(root, %d)" % i, "Left": left(0)}),
    ]
    return layer("Cell%d" % i, items, visible="nmCellOn(root, %d)" % i)


def dash_box():
    return layer("Dash", [
        rect("Dash_Bg", 0, 0, DASH_CELLS * CELL_W + 2 * PAD, H, PANEL, r=R,
             bind={"Width": "nmDashW(root, %d, %d)" % (CELL_W, PAD)}),
    ] + [cell(DASH_ID + j, dash=True) for j in range(DASH_CELLS)], visible="nmHasDash(root)")


def row():
    fill_w = "nmFillW(root, %d)" % FILL_MIN
    block_left = "nmBlockLeft(root, %d, %d, %d, %d)" % (W, FILL_MIN, CELL_W, PAD)
    fill = layer("Fill", [
        rect("Fill_Bg", 0, 0, FILL_MIN, H, ORANGE_FILL, r=R, bind={"Left": block_left, "Width": fill_w}),
        # Squares off the orange cell's right edge where the setting cells start.
        rect("Fill_Square", FILL_MIN - R, 0, R, H, ORANGE_FILL,
             bind={"Left": "nmFillRight(root, %d, %d, %d, %d, %d)" % (W, FILL_MIN, CELL_W, PAD, R)}),
        text("Fill_Reason", 0, 3, FILL_MIN, 14, "Left dial missing", LABEL, INK_SUB,
             bind={"Text": "nmReason(root)", "Left": block_left, "Width": fill_w}),
        text("Fill_Value", 0, 17, FILL_MIN, 21, "TC2, ARB R", VALUE, INK, weight="SemiBold",
             bind={"Text": "nmValue(root)", "Left": block_left, "Width": fill_w}),
    ], visible="nmHasFill(root)")
    return layer("Settings", [
        rect("Block_Bg", W - 6 * CELL_W - 2 * PAD, 0, 6 * CELL_W + 2 * PAD, H, PANEL, r=R,
             bind={"Left": block_left, "Width": "nmBlockW(root, %d, %d, %d)" % (FILL_MIN, CELL_W, PAD)}),
        fill,
    ] + [cell(i) for i in range(MAX_CELLS)] + [dash_box()], visible="nmVisible(root)")


def build():
    return {
        "DashboardDebugManager": {"_dashSettingsStores": {}},
        "Version": 2,
        "Id": "7f845fd4-2ef6-4b7d-b741-ef80cba24a28",
        "BaseHeight": H + TOP,
        "BaseWidth": W,
        "BackgroundColor": "#FF000000",
        "Screens": [{
            "RenderingSkip": 0, "Name": "Screen", "InGameScreen": True, "IdleScreen": True, "PitScreen": False,
            "ScreenId": "ea69328b-d524-4fe1-8583-f8208a954765", "AllowOverlays": True,
            "IsForegroundLayer": False, "IsOverlayLayer": False,
            "OverlayTriggerExpression": {"Expression": ""}, "ScreenEnabledExpression": {"Expression": ""},
            "OverlayMaxDuration": 0, "OverlayMinDuration": 0, "IsBackgroundLayer": False,
            "BackgroundColor": CLEAR, "Items": [row()], "MinimumRefreshIntervalMS": 0.0,
        }],
        "SnapToGrid": False, "HideLabels": False, "ShowForeground": True, "ForegroundOpacity": 100.0,
        "ShowBackground": False, "BackgroundOpacity": 100.0, "ShowBoundingRectangles": False, "GridSize": 10,
        "Images": [],
        "Metadata": {
            "SettingsBuilder": {"Settings": [], "IsEditMode": False}, "ScreenCount": 1.0,
            "InGameScreensIndexs": [0], "IdleScreensIndexs": [0], "MainPreviewIndex": 0, "IsOverlay": True,
            "OverlaySizeWarning": False, "MetadataVersion": 2.0, "EnableOnDashboardMessaging": True,
            "PitScreensIndexs": [], "PreferredTouchMode": 0, "SimHubVersion": "9.12.8",
            "Title": None, "Width": float(W), "Height": float(H + TOP), "DashboardVersion": "",
        },
        "ShowOnScreenControls": True, "IsOverlay": True, "EnableClickThroughOverlay": True,
        "EnableOnDashboardMessaging": True, "UseStrictJSIsolation": False, "UseStrictJSIsolationWarning": True,
    }


def metadata():
    return {
        "SettingsBuilder": {"Settings": [], "IsEditMode": False, "Prefix": None}, "ScreenCount": 1.0,
        "InGameScreensIndexs": [0], "IdleScreensIndexs": [0], "MainPreviewIndex": 0, "IsOverlay": True,
        "OverlaySizeWarning": False, "MetadataVersion": 2.0, "EnableOnDashboardMessaging": True,
        "PitScreensIndexs": [], "PreferredTouchMode": 0, "SimHubVersion": "9.12.8", "Category": None,
        "Title": None, "Description": None, "Author": None, "Width": float(W), "Height": float(H + TOP),
        "DashboardVersion": "",
    }


if __name__ == "__main__":
    with open(OUT, "w", encoding="utf-8") as f:
        json.dump(build(), f, ensure_ascii=True, separators=(",", ":"))
    with open(OUT + ".metadata", "w", encoding="utf-8") as f:
        json.dump(metadata(), f, indent=2)
    print("wrote", OUT, "(%dx%d)" % (W, H + TOP))
