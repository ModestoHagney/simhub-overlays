"""Renders a built .djson overlay to an HTML page, running its bindings with the overlay's own JS.

    python build/render_djson.py <overlay.djson> <scenario.js> <out.html>

The scenario script sets P (property name -> value) and may define step(i) to change P frame by frame
(sim time in seconds goes in P.__t); the page runs FRAMES frames, evaluating every binding each frame with
its own `root` object, like SimHub does, then draws the last frame. Open the page (or screenshot it with
headless Edge) to check a build without SimHub. Approximate: fonts, monospacing and rounding differ a little.
"""
import glob
import json
import os
import sys

PAGE = r"""<!doctype html><html><head><meta charset="utf-8">
<style>
%(fonts)s
body { margin:0; background:%(bg)s; font-family:'Chakra Petch'; }
#stage { position:relative; width:%(w)dpx; height:%(h)dpx; margin:%(m)dpx; outline:%(outline)s; }
.it { position:absolute; box-sizing:border-box; overflow:visible; }
.tx { display:flex; white-space:nowrap; line-height:1; font-variant-numeric:tabular-nums; }
</style></head><body><div id="stage"></div>
<script>
let __simNow = 0;
const __RealDate = Date;
Date = function () { return { getTime: () => __simNow }; };
const P = {};
function $prop(k) { return k in P ? P[k] : null; }
function isnull(v, d) { return v == null ? d : v; }
function format(n, f) { n = Number(n); return String(Math.trunc(n)).padStart(f.length, '0'); }
</script>
%(scripts)s
<script>
const DASH = %(dash)s;
const FRAMES = typeof SCENARIO_FRAMES !== 'undefined' ? SCENARIO_FRAMES : 1;
const W8 = { Medium: 500, SemiBold: 600, Bold: 700, Normal: 400, Regular: 400 };
function col(c) {
  if (!c || typeof c !== 'string' || c[0] !== '#') return 'transparent';
  const h = c.substring(1);
  if (h.length === 6) return '#' + h;
  const a = parseInt(h.substr(0, 2), 16) / 255;
  return 'rgba(' + parseInt(h.substr(2, 2), 16) + ',' + parseInt(h.substr(4, 2), 16) + ',' + parseInt(h.substr(6, 2), 16) + ',' + a.toFixed(3) + ')';
}
// Every binding gets its own root and compiled function.
const binds = [];
function prep(item) {
  item.__b = {};
  for (const k in (item.Bindings || {})) {
    const f = item.Bindings[k].Formula;
    if (!f) continue;
    const b = { fn: new Function('root', f.Expression), root: {}, v: undefined };
    item.__b[k] = b; binds.push(b);
  }
  const bs = item.BorderStyle && item.BorderStyle.Bindings;
  if (bs) for (const k in bs) { const b = { fn: new Function('root', bs[k].Formula.Expression), root: {}, v: undefined }; item.__b['Border.' + k] = b; binds.push(b); }
  (item.Childrens || []).forEach(prep);
}
DASH.Screens[0].Items.forEach(prep);
let errors = {};
function evalAll() {
  binds.forEach(b => { try { b.v = b.fn(b.root); } catch (e) { b.v = undefined; errors[String(e)] = (errors[String(e)] || 0) + 1; } });
}
for (let i = 0; i < FRAMES; i++) {
  if (typeof step === 'function') step(i);
  __simNow = Math.round((P.__t || 0) * 1000);
  evalAll();
}
function val(item, k) { const b = item.__b[k]; return b && b.v !== undefined ? b.v : item[k]; }
const stage = document.getElementById('stage');
function draw(item) {
  if (val(item, 'Visible') === false) return;
  if (item.Childrens) { item.Childrens.forEach(draw); return; }
  const d = document.createElement('div');
  d.className = 'it';
  d.style.left = val(item, 'Left') + 'px'; d.style.top = val(item, 'Top') + 'px';
  d.style.width = val(item, 'Width') + 'px'; d.style.height = val(item, 'Height') + 'px';
  d.style.background = col(val(item, 'BackgroundColor'));
  const bsty = item.BorderStyle || {};
  d.style.borderRadius = [bsty.RadiusTopLeft || 0, bsty.RadiusTopRight || 0, bsty.RadiusBottomRight || 0, bsty.RadiusBottomLeft || 0].map(r => r + 'px').join(' ');
  if (bsty.BorderTop) {
    const bc = item.__b['Border.BorderColor'] ? item.__b['Border.BorderColor'].v : bsty.BorderColor;
    d.style.border = bsty.BorderTop + 'px solid ' + col(bc);
  }
  if (item.IsTextItem) {
    d.classList.add('tx');
    d.textContent = val(item, 'Text');
    d.style.color = col(val(item, 'TextColor'));
    d.style.fontSize = val(item, 'FontSize') + 'px';
    d.style.fontWeight = W8[item.FontWeight] || 400;
    d.style.fontFamily = "'" + item.Font + "'";
    d.style.justifyContent = ['flex-start', 'center', 'flex-end'][item.HorizontalAlignment || 0];
    d.style.alignItems = ['flex-start', 'center', 'flex-end'][item.VerticalAlignment == null ? 1 : item.VerticalAlignment];
    const rot = val(item, 'Rotation');
    if (rot) d.style.transform = 'rotate(' + rot + 'deg)';
  }
  stage.appendChild(d);
}
DASH.Screens[0].Items.forEach(draw);
const errs = Object.keys(errors);
if (errs.length) { const e = document.createElement('pre'); e.style.color = '#f66'; e.textContent = errs.map(k => errors[k] + 'x ' + k).join('\n'); document.body.appendChild(e); }
</script></body></html>"""


def main(djson, scenario, out, bg="#3A4450", margin=20, outline=True):
    with open(djson, encoding="utf-8") as f:
        dash = json.load(f)
    js_dir = os.path.join(os.path.dirname(djson), "JavascriptExtensions")
    scripts = [scenario] + sorted(glob.glob(os.path.join(js_dir, "*.js")))
    tags = "\n".join('<script src="file:///%s"></script>' % p.replace("\\", "/") for p in scripts)
    fdir = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "_Niftyfi.sh Relative", "_SHFonts")
    fonts = "".join("@font-face { font-family:'Chakra Petch'; font-weight:%d; src:url('file:///%s'); }\n"
                    % (w, os.path.abspath(os.path.join(fdir, "ChakraPetch-%s.ttf" % n)).replace("\\", "/"))
                    for w, n in [(400, "Regular"), (500, "Medium"), (600, "SemiBold"), (700, "Bold")])
    html = PAGE % {"outline": "1px dashed rgba(255,255,255,0.25)" if outline else "none", "fonts": fonts, "bg": bg, "w": dash["BaseWidth"], "h": dash["BaseHeight"], "m": margin,
                   "scripts": tags, "dash": json.dumps(dash)}
    with open(out, "w", encoding="utf-8") as f:
        f.write(html)


if __name__ == "__main__":
    # --clean: no dashed frame (for screenshots that go in the README)
    main(*[os.path.abspath(a) for a in sys.argv[1:4]], outline="--clean" not in sys.argv)
