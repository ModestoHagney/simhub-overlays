import json
import os

# Pit speed guide on the left, traffic pop-up in the centre of a fixed 1000x120 frame, scaled by SC.
# The overlay folders live in this repo; SimHub sees them through folder links in DashTemplates.
REPO = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
DASH_DIR = os.path.join(REPO, "_Niftyfi.sh Rejoin")
OUT = DASH_DIR + r"\_Niftyfi.sh Rejoin.djson"
NS = "SimHub.Plugins.OutputPlugins.GraphicalDash.Models."
FONT = "Chakra Petch"
CLEAR = "#00000000"
INK = "#FF15181C"
WHITE = "#FFFFFFFF"
TAB_BG = "#D115181C"

H = 58
PIT_W = 200
GAP = 6
POP_X = PIT_W + GAP
POP_W = 280

# Layout below is in design units (the approved mock-up); SC scales it to pixels (user picked +20%).
SC = 1.2


def p(v):
    return int(round(v * SC))


def span(x, w):
    return p(x + w) - p(x)


# Fixed frame, never change it: the user positions the overlay once, with the rejoin pop-up dead centre.
# Everything is drawn at an offset so the pop-up's centre is the frame's centre.
FRAME_W, FRAME_H = 1000, 120
OX = FRAME_W // 2 - p(POP_X + POP_W / 2)
OY = (FRAME_H - p(H)) // 2

LABEL = 11.9
BIG = 24
GAP_SIZE = 28


def js(expr):
    return {"Formula": {"JSExt": 1, "Interpreter": 1, "Expression": "return " + expr + ";"}, "Mode": 2}


def common(name, x, y, w, h):
    return {"Height": float(span(y, h)), "Left": float(OX + p(x)), "Top": float(OY + p(y)), "Visible": True,
            "BlinkPhasisInverted": False, "Width": float(span(x, w)), "Name": name, "RenderingSkip": 0,
            "MinimumRefreshIntervalMS": 0.0}


def rect(name, x, y, w, h, bg, r=None, bind=None, px_w=None):
    item = {"$type": NS + "RectangleItem, SimHub.Plugins", "IsRectangleItem": True, "BackgroundColor": bg}
    style = {"BorderColor": CLEAR}
    if r:
        r = max(1, p(r))
        style.update({"RadiusTopLeft": r, "RadiusTopRight": r, "RadiusBottomRight": r, "RadiusBottomLeft": r})
    item["BorderStyle"] = style
    item.update(common(name, x, y, w, h))
    if px_w:
        # Thin lines keep an exact pixel width (scaling + rounding would make some 2px and others 3px).
        item["Width"] = float(px_w)
        item["Left"] = float(OX + p(x + w / 2) - px_w // 2)
    if bind:
        item["Bindings"] = {k: js(v) for k, v in bind.items()}
    return item


def text(name, x, y, w, h, sample, size, color=INK, align=0, weight="Medium", bind=None, mono=False):
    size = round(size * SC, 1)
    item = {"$type": NS + "TextItem, SimHub.Plugins", "IsTextItem": True, "Font": FONT, "FontWeight": weight,
            "FontSize": size, "Text": sample, "TextColor": color, "HorizontalAlignment": align, "VerticalAlignment": 1}
    if mono:
        item.update({"UseMonospacedText": True, "CharWidth": round(size * 0.6, 1),
                     "SpecialCharsWidth": round(size * 0.31, 1), "SpecialChars": ":. "})
    item["BackgroundColor"] = CLEAR
    item["BorderStyle"] = {"BorderColor": CLEAR}
    item.update(common(name, x, y, w, h))
    if bind:
        item["Bindings"] = {k: js(v) for k, v in bind.items()}
    return item


def layer(name, children, visible=None):
    item = {"$type": NS + "Layer, SimHub.Plugins", "Group": True, "Repetitions": 0, "Childrens": children,
            "Visible": True, "BlinkPhasisInverted": False, "Name": name, "RenderingSkip": 0,
            "MinimumRefreshIntervalMS": 0.0}
    if visible:
        item["Bindings"] = {"Visible": js(visible)}
    return item


def pit_speed():
    tick_x = 8 + round(184 * 0.25)
    return layer("Pit Speed", [
        rect("Pit_Bg", 0, 0, PIT_W, H, "#D9FFE04C", r=8, bind={"BackgroundColor": "npBg()"}),
        text("Pit_Label", 14, 9, 96, 16, "PIT ENTRY", LABEL, bind={"Text": "npLabel()", "TextColor": "npSub()"}),
        text("Pit_Delta", 14, 23, 96, 28, "+14", BIG, weight="Bold", mono=True,
             bind={"Text": "npDeltaText()", "TextColor": "npFg()"}),
        rect("Pit_Div", 112, 12, 2, 32, "#4015181C", bind={"BackgroundColor": "npDiv()"}, px_w=2),
        text("Pit_LimLabel", 114, 9, 86, 16, "LIMITER", LABEL, align=1, bind={"TextColor": "npSub()"}),
        text("Pit_Lim", 114, 23, 86, 28, "OFF", BIG, align=1, weight="Bold",
             bind={"Text": "npLimiterText()", "TextColor": "npFg()"}),
        rect("Pit_Track", 8, 50, 184, 3, "#2E15181C", r=2, bind={"BackgroundColor": "npTrack()"}),
        rect("Pit_Fill", 8, 50, 60, 3, "#8C15181C", r=2, bind={"BackgroundColor": "npFill()", "Width": "npFillW(%d)" % span(8, 184)}),
        rect("Pit_TickEdge", tick_x - 2, 45, 4, 13, "#8015181C", r=1, px_w=4),
        rect("Pit_Tick", tick_x - 1, 46, 2, 11, WHITE, r=1, px_w=2),
    ], visible="npVisible(root)")


def popup():
    x = POP_X
    return layer("Traffic", [
        rect("Pop_Bg", x, 0, POP_W, H, "#D9FF8C00", r=8, bind={"BackgroundColor": "nrBg()"}),
        text("Pop_Label", x + 14, 9, 118, 16, "REJOIN", LABEL, bind={"Text": "nrLabel(root)", "TextColor": "nrSub()"}),
        text("Pop_State", x + 14, 23, 118, 28, "CARE", BIG, weight="Bold",
             bind={"Text": "nrStateText()", "TextColor": "nrFg()"}),
        # Only when there's a car and gap on the right to divide from.
        rect("Pop_Div", x + 131, 12, 2, 34, "#4015181C", bind={"BackgroundColor": "nrDiv()", "Visible": "nrUnitVisible()"},
             px_w=2),
        # Car number: plain in single-class races, in a dark tab with a class-colour stripe in multiclass.
        text("Pop_More", x + 150, 9, 64, 16, "+2", LABEL, align=2, weight="Bold",
             bind={"Text": "nrMoreText()", "TextColor": "nrSub()"}),
        text("Pop_Car", x + 200, 9, 66, 16, "#27", LABEL, align=2,
             bind={"Text": "nrPlainCarText()", "TextColor": "nrSub()"}),
        layer("Pop_Tab", [
            rect("Pop_TabBg", x + 220, 9, 46, 16, TAB_BG, r=3),
            rect("Pop_TabStripe", x + 224, 12, 4, 10, "#FFC77DFF", r=1, bind={"BackgroundColor": "nrClassColor()"}),
            text("Pop_TabCar", x + 230, 9, 34, 16, "#27", LABEL, "#FFE6E8EB", align=1, weight="SemiBold",
                 bind={"Text": "nrTabText()"}),
        ], visible="nrTabVisible()"),
        text("Pop_Gap", x + 140, 22, 110, 30, "2.4", GAP_SIZE, align=2, weight="SemiBold", mono=True,
             bind={"Text": "nrGapText()", "TextColor": "nrFg()"}),
        text("Pop_Unit", x + 251, 31, 14, 18, "s", 14, bind={"TextColor": "nrFg()", "Visible": "nrUnitVisible()"}),
        rect("Pop_Bar", x + 8, 50, 180, 3, "#5915181C", r=2,
             bind={"BackgroundColor": "nrBar()", "Width": "nrBarW(%d)" % span(x + 8, POP_W - 16), "Visible": "nrBarVisible()"}),
    ], visible="nrVisible(root)")


def build():
    return {
        "DashboardDebugManager": {"_dashSettingsStores": {}},
        "Version": 2,
        "Id": "5b0e7f3a-2c61-4f7e-9a3d-8e4c1b6d2f90",
        "BaseHeight": FRAME_H,
        "BaseWidth": FRAME_W,
        "BackgroundColor": "#FF000000",
        "Screens": [{
            "RenderingSkip": 0, "Name": "Screen", "InGameScreen": True, "IdleScreen": True, "PitScreen": False,
            "ScreenId": "9d4a6c2e-7b1f-4e38-a5c0-3f2e8d1b7a64", "AllowOverlays": True,
            "IsForegroundLayer": False, "IsOverlayLayer": False,
            "OverlayTriggerExpression": {"Expression": ""}, "ScreenEnabledExpression": {"Expression": ""},
            "OverlayMaxDuration": 0, "OverlayMinDuration": 0, "IsBackgroundLayer": False,
            "BackgroundColor": CLEAR, "Items": [pit_speed(), popup()], "MinimumRefreshIntervalMS": 0.0,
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
            "Title": None, "Width": float(FRAME_W), "Height": float(FRAME_H), "DashboardVersion": "",
        },
        "ShowOnScreenControls": True, "IsOverlay": True, "EnableClickThroughOverlay": True,
        "EnableOnDashboardMessaging": True, "UseStrictJSIsolation": False, "UseStrictJSIsolationWarning": True,
    }


if __name__ == "__main__":
    dash = build()
    with open(OUT, "w", encoding="utf-8") as f:
        json.dump(dash, f, ensure_ascii=True, separators=(",", ":"))
    print("wrote", OUT, "(frame %dx%d, pop-up at x %d-%d)" % (FRAME_W, FRAME_H, OX + p(POP_X), OX + p(POP_X + POP_W)))
