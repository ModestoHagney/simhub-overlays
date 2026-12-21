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

H = 76 / 1.2   # 76 px once scaled: the same height as the pit guide
DY = (H - 58) / 2   # the pop-up was laid out 58 high; its contents move down to stay centred
PIT_W = 200  # popup position only; the pit guide has its own px layout below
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


# Pit guide: 250x76 px, right edge GAP before the pop-up, centred in the frame. Laid out in px (not design units).
GUIDE_W, GUIDE_H = 250, 76
GL = OX + p(POP_X) - p(GAP) - GUIDE_W
GT = (FRAME_H - GUIDE_H) // 2
BAR_W = GUIDE_W - 16
BAR_Y, BAR_H = 54, 14
SPEED_PX = 42
CHAR_W = round(SPEED_PX * SC / SC * 0.6, 1)  # text() scales size by SC, so this is the px digit width


def at(item, x, y, w, h):
    item.update({"Left": float(GL + x), "Top": float(GT + y), "Width": float(w), "Height": float(h)})
    return item


def pit_speed():
    f = 1 / SC  # text() and rect() radius multiply by SC
    tone = {"BackgroundColor": "npTone()"}
    return layer("Pit Speed", [
        at(rect("Pit_Bg", 0, 0, 1, 1, "#D95FB0FF", r=8 * f, bind={"BackgroundColor": "npBg()"}), 0, 0, GUIDE_W, GUIDE_H),
        at(text("Pit_Speed", 0, 0, 1, 1, "58", SPEED_PX * f, weight="Bold", mono=True, bind={"Text": "npSpeedText()"}),
           12, 2, 120, 50),
        at(text("Pit_Target", 0, 0, 1, 1, "/ 60", 20 * f, weight="Bold",
                bind={"Text": "npTargetText()", "Left": "npTargetLeft(%d, %s)" % (GL + 12, CHAR_W)}),
           12 + 2 * CHAR_W, 8, 64, 26),
        at(text("Pit_Label", 0, 0, 1, 1, "ENTRY 120 m", 17 * f, align=2, weight="Bold", bind={"Text": "npLabel()"}),
           96, 5, 146, 22),
        at(rect("Pit_Pill", 0, 0, 1, 1, "#FF4FE08F", r=4 * f, bind={"BackgroundColor": "npPillBg()"}),
           GUIDE_W - 8 - 80, 28, 80, 21),
        at(text("Pit_Limiter", 0, 0, 1, 1, "LIMITER", 14 * f, align=1, weight="Bold", bind={"TextColor": "npPillText()"}),
           GUIDE_W - 8 - 80, 28, 80, 21),
        layer("Pit_Bar", [
            at(rect("Pit_Track", 0, 0, 1, 1, "#1A000000", r=4 * f), 8, BAR_Y, BAR_W, BAR_H),
            at(rect("Pit_FillL", 0, 0, 1, 1, "#FF2E6FB5", r=4 * f,
                    bind={**tone, "Width": "npBarW(root, %d)" % BAR_W}), 8, BAR_Y, BAR_W // 2, BAR_H),
            at(rect("Pit_FillR", 0, 0, 1, 1, "#FF2E6FB5", r=4 * f,
                    bind={**tone, "Width": "npBarW(root, %d)" % BAR_W,
                          "Left": "npBarRightLeft(root, %d, %d)" % (GL + 8, BAR_W)}), 8 + BAR_W // 2, BAR_Y, BAR_W // 2, BAR_H),
        ], visible="npBarVisible()"),
    ], visible="npVisible(root)")


def popup():
    x = POP_X
    return layer("Traffic", [
        rect("Pop_Bg", x, 0, POP_W, H, "#D9FF8C00", r=8, bind={"BackgroundColor": "nrBg()"}),
        text("Pop_Label", x + 14, DY + 9, 118, 16, "REJOIN", LABEL, bind={"Text": "nrLabel(root)", "TextColor": "nrSub()"}),
        text("Pop_State", x + 14, DY + 23, 118, 28, "CARE", BIG, weight="Bold",
             bind={"Text": "nrStateText()", "TextColor": "nrFg()"}),
        # Only when there's a car and gap on the right to divide from.
        rect("Pop_Div", x + 131, DY + 12, 2, 34, "#4015181C", bind={"BackgroundColor": "nrDiv()", "Visible": "nrUnitVisible()"},
             px_w=2),
        # Car number: plain in single-class races, in a dark tab with a class-colour stripe in multiclass.
        text("Pop_More", x + 150, DY + 9, 64, 16, "+2", LABEL, align=2, weight="Bold",
             bind={"Text": "nrMoreText()", "TextColor": "nrSub()"}),
        text("Pop_Car", x + 200, DY + 9, 66, 16, "#27", LABEL, align=2,
             bind={"Text": "nrPlainCarText()", "TextColor": "nrSub()"}),
        layer("Pop_Tab", [
            rect("Pop_TabBg", x + 220, DY + 9, 46, 16, TAB_BG, r=3),
            rect("Pop_TabStripe", x + 224, DY + 12, 4, 10, "#FFC77DFF", r=1, bind={"BackgroundColor": "nrClassColor()"}),
            text("Pop_TabCar", x + 230, DY + 9, 34, 16, "#27", LABEL, "#FFE6E8EB", align=1, weight="SemiBold",
                 bind={"Text": "nrTabText()"}),
        ], visible="nrTabVisible()"),
        text("Pop_Gap", x + 140, DY + 22, 110, 30, "2.4", GAP_SIZE, align=2, weight="SemiBold", mono=True,
             bind={"Text": "nrGapText()", "TextColor": "nrFg()"}),
        text("Pop_Unit", x + 251, DY + 31, 14, 18, "s", 14, bind={"TextColor": "nrFg()", "Visible": "nrUnitVisible()"}),
        rect("Pop_Bar", x + 8, DY + 50, 180, 3, "#5915181C", r=2,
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
