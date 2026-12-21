import json
import os
import shutil

# Test overlay: raw iRacing lap values, to see why hillclimb runs sometimes don't count as a lap.
# Native pixels at the relative's scale (labels 11.9, values 17.5, like the fuel overlay).
REPO = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
DASH_DIR = os.path.join(REPO, "_Niftyfi.sh Test")
OUT = os.path.join(DASH_DIR, "_Niftyfi.sh Test.djson")
NS = "SimHub.Plugins.OutputPlugins.GraphicalDash.Models."
FONT = "Chakra Petch"
CLEAR = "#00000000"
TEXT = "#FFE6E8EB"
LABEL_C = "#FF8A939E"
PANEL = "#D90F1318"
DIVIDER = "#FF2A313A"
TEL = "DataCorePlugin.GameRawData.Telemetry."

PAD = 3
H = 41
LABEL, VALUE = 11.9, 17.5
# (label, width, expression): raw values exactly as SimHub passes them, no formatting.
RAW = "var v = $prop('%s%s'); return v == null ? 'null' : String(v);"
CELLS = [("LapDistPct", 96, "var v = $prop('%sLapDistPct'); return v == null ? 'null' : Number(v).toFixed(4);" % TEL)]
CELLS += [("LapCompleted", 136, RAW % (TEL, "LapCompleted")),
          ("LapLastLapTime", 136, "var v = $prop('%sLapLastLapTime'); return v == null ? 'null' : Number(v).toFixed(4);" % TEL),
          # TC check: the throttle you press against the throttle the car gets; they split if TC cuts power.
          ("ThrottleRaw", 110, "var v = $prop('%sThrottleRaw'); return v == null ? 'null' : Number(v).toFixed(4);" % TEL),
          ("Throttle", 110, "var v = $prop('%sThrottle'); return v == null ? 'null' : Number(v).toFixed(4);" % TEL)]
W = sum(w for _, w, _ in CELLS) + 2 * PAD


def common(name, x, y, w, h):
    return {"Height": float(h), "Left": float(x), "Top": float(y), "Visible": True, "BlinkPhasisInverted": False,
            "Width": float(w), "Name": name, "RenderingSkip": 0, "MinimumRefreshIntervalMS": 0.0}


def rect(name, x, y, w, h, bg, r=0):
    style = {"BorderColor": CLEAR}
    if r:
        style.update({"RadiusTopLeft": r, "RadiusTopRight": r, "RadiusBottomRight": r, "RadiusBottomLeft": r})
    item = {"$type": NS + "RectangleItem, SimHub.Plugins", "IsRectangleItem": True, "BackgroundColor": bg,
            "BorderStyle": style}
    item.update(common(name, x, y, w, h))
    return item


def text(name, x, y, w, h, sample, size, color, weight="Medium", expr=None):
    item = {"$type": NS + "TextItem, SimHub.Plugins", "IsTextItem": True, "Font": FONT, "FontWeight": weight,
            "FontSize": size, "Text": sample, "TextColor": color, "HorizontalAlignment": 1, "VerticalAlignment": 1,
            "BackgroundColor": CLEAR, "BorderStyle": {"BorderColor": CLEAR}}
    item.update(common(name, x, y, w, h))
    if expr:
        item["Bindings"] = {"Text": {"Formula": {"JSExt": 0, "Interpreter": 1, "Expression": expr}, "Mode": 2}}
    return item


def items():
    out = [rect("Bg", 0, 0, W, H, PANEL, r=7)]
    x = PAD
    for i, (label, w, expr) in enumerate(CELLS):
        if i:
            out.append(rect(label + "_Div", x - 1, 8, 2, H - 16, DIVIDER))
        out.append(text(label + "_Label", x, 3, w, 14, label, LABEL, LABEL_C))
        out.append(text(label + "_Value", x, 17, w, 21, "--", VALUE, TEXT, weight="SemiBold", expr=expr))
        x += w
    return out


def metadata():
    return {"SettingsBuilder": {"Settings": [], "IsEditMode": False}, "ScreenCount": 1.0,
            "InGameScreensIndexs": [0], "IdleScreensIndexs": [0], "MainPreviewIndex": 0, "IsOverlay": True,
            "OverlaySizeWarning": False, "MetadataVersion": 2.0, "EnableOnDashboardMessaging": True,
            "PitScreensIndexs": [], "PreferredTouchMode": 0, "SimHubVersion": "9.12.8",
            "Title": None, "Width": float(W), "Height": float(H), "DashboardVersion": ""}


def build():
    return {
        "DashboardDebugManager": {"_dashSettingsStores": {}}, "Version": 2,
        "Id": "5b0c2e7a-3f41-4c8e-9d6a-1e2f3a4b5c6d", "BaseHeight": H, "BaseWidth": W, "BackgroundColor": "#FF000000",
        "Screens": [{
            "RenderingSkip": 0, "Name": "Screen", "InGameScreen": True, "IdleScreen": True, "PitScreen": False,
            "ScreenId": "8c1d2e3f-4a5b-4c6d-8e7f-9a0b1c2d3e4f", "AllowOverlays": True,
            "IsForegroundLayer": False, "IsOverlayLayer": False,
            "OverlayTriggerExpression": {"Expression": ""}, "ScreenEnabledExpression": {"Expression": ""},
            "OverlayMaxDuration": 0, "OverlayMinDuration": 0, "IsBackgroundLayer": False,
            "BackgroundColor": CLEAR, "Items": items(), "MinimumRefreshIntervalMS": 0.0,
        }],
        "SnapToGrid": False, "HideLabels": False, "ShowForeground": True, "ForegroundOpacity": 100.0,
        "ShowBackground": False, "BackgroundOpacity": 100.0, "ShowBoundingRectangles": False, "GridSize": 10,
        "Images": [], "Metadata": metadata(),
        "ShowOnScreenControls": True, "IsOverlay": True, "EnableClickThroughOverlay": True,
        "EnableOnDashboardMessaging": True, "UseStrictJSIsolation": False, "UseStrictJSIsolationWarning": True,
    }


if __name__ == "__main__":
    os.makedirs(DASH_DIR, exist_ok=True)
    fonts = os.path.join(DASH_DIR, "_SHFonts")
    if not os.path.isdir(fonts):
        shutil.copytree(os.path.join(REPO, "_Niftyfi.sh Relative", "_SHFonts"), fonts)
    with open(OUT, "w", encoding="utf-8") as f:
        json.dump(build(), f, ensure_ascii=True, separators=(",", ":"))
    with open(OUT + ".metadata", "w", encoding="utf-8") as f:
        json.dump(metadata(), f, indent=2)
    print("wrote", OUT, "(%dx%d)" % (W, H))
