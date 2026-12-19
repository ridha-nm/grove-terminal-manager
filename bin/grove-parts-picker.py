#!/usr/bin/env python3
"""grove-parts-picker — build parts-picker.html: tick which parts (roles) of each animal can be recoloured.
Export the JSON it produces, then run:  python3 bin/grove-apply-parts.py <exported>.json
"""
import json
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent


def main():
    packs = []
    for f in sorted((Path.home() / ".grove" / "animals").glob("*.json")):
        try:
            p = json.loads(f.read_text())
            if p.get("name") and p.get("frames"):
                packs.append({"name": p["name"], "label": p.get("label", p["name"]),
                              "palette": p["palette"], "roles": p.get("roles", {}),
                              "frame": (p["frames"].get("working") or p["frames"]["idle"])[0]})
        except Exception:
            pass
    html = TEMPLATE.replace("__PACKS__", json.dumps(packs))
    out = REPO / "parts-picker.html"
    out.write_text(html)
    print(f"wrote {out} — {len(packs)} animals")


TEMPLATE = r'''<!doctype html>
<html>
<head>
<meta charset="utf-8">
<title>Pixel Grove — choose what can be changed</title>
<style>
  * { box-sizing: border-box; }
  body { margin: 0; background: #0f1330; color: #ffe9c9; font-family: ui-monospace, Menlo, monospace; padding: 18px 22px 100px; }
  h1 { font-size: 18px; letter-spacing: 4px; margin: 0 0 4px; }
  .sub { color: #9b90c4; font-size: 11px; line-height: 1.6; margin-bottom: 12px; }
  .bar { position: sticky; top: 0; background: #0f1330; padding: 8px 0 12px; z-index: 5; display: flex; gap: 10px; align-items: center; border-bottom: 2px solid #2c2a52; margin-bottom: 14px; }
  button { font: 700 10px ui-monospace, Menlo, monospace; letter-spacing: 1.5px; background: #ffe9c9; color: #14162b; border: 2px solid #ffe9c9; padding: 6px 10px; cursor: pointer; }
  button.ghost { background: transparent; color: #d9c6ee; border-color: #3d3766; }
  #status { font-size: 10px; color: #8ff0c4; }
  .grid { display: grid; grid-template-columns: repeat(auto-fill, minmax(330px, 1fr)); gap: 12px; }
  .card { border: 2px solid #3d3766; background: #171a38; padding: 10px 12px 12px; }
  .head { display: flex; align-items: center; gap: 10px; margin-bottom: 8px; }
  canvas { background: #0c0f24; border: 2px solid #2c2a52; image-rendering: pixelated; width: 64px; height: 64px; flex: none; }
  .name { font-size: 12px; font-weight: 800; letter-spacing: 1px; }
  .meta { font-size: 8px; color: #9b90c4; }
  .part { display: flex; align-items: center; gap: 6px; margin: 4px 0; font-size: 10px; }
  .part input { width: 14px; height: 14px; accent-color: #ffe9c9; }
  .pname { width: 62px; text-transform: uppercase; color: #e9dff7; letter-spacing: 1px; }
  .swatches { display: flex; gap: 2px; flex-wrap: wrap; }
  .sw { width: 12px; height: 12px; border: 1px solid #00000066; }
  .fixed { font-size: 8px; color: #77719e; margin-top: 6px; }
</style>
</head>
<body>
<h1>PIXEL GROVE · PICK WHAT CAN BE CHANGED</h1>
<div class="sub">
  Tick the parts each animal may recolour. Unticked parts (and everything not listed: outline, eyes, nose, mouth, face / belly highlights, leaves, grass, props, bowl) become fixed.<br>
  Then click <b>EXPORT animal-parts.json</b> and send that file — it is applied to all packs.
</div>
<div class="bar">
  <button id="export">EXPORT animal-parts.json</button>
  <button class="ghost" id="all">tick all</button>
  <button class="ghost" id="none">untick all</button>
  <span id="status"></span>
</div>
<div class="grid" id="grid"></div>
<script>
"use strict";
const PACKS = __PACKS__;
const grid = document.getElementById("grid");
for (const pack of PACKS) {
  const card = document.createElement("div"); card.className = "card"; card.dataset.animal = pack.name;
  const head = document.createElement("div"); head.className = "head";
  const cv = document.createElement("canvas"); cv.width = 64; cv.height = 64;
  drawFrame(cv, pack.frame, pack.palette);
  const info = document.createElement("div");
  const roleNames = Object.keys(pack.roles || {});
  info.innerHTML = `<div class="name">${pack.label || pack.name}</div><div class="meta">${roleNames.length ? roleNames.length + " changeable part(s) detected" : "no changeable parts"}</div>`;
  head.appendChild(cv); head.appendChild(info); card.appendChild(head);
  for (const role of roleNames) {
    const row = document.createElement("label"); row.className = "part";
    const cb = document.createElement("input"); cb.type = "checkbox"; cb.checked = true; cb.dataset.role = role;
    const nm = document.createElement("span"); nm.className = "pname"; nm.textContent = role;
    const sw = document.createElement("span"); sw.className = "swatches";
    for (const ch of pack.roles[role]) {
      const d = document.createElement("span"); d.className = "sw"; d.style.background = pack.palette[ch] || "#fff"; d.title = ch + " " + (pack.palette[ch] || ""); sw.appendChild(d);
    }
    row.appendChild(cb); row.appendChild(nm); row.appendChild(sw);
    card.appendChild(row);
  }
  if (!roleNames.length) {
    const d = document.createElement("div"); d.className = "fixed"; d.textContent = "all colours fixed";
    card.appendChild(d);
  }
  grid.appendChild(card);
}
function drawFrame(cv, frame, pal) {
  const ctx = cv.getContext("2d");
  const rows = frame.length, cols = Math.max(...frame.map(r => r.length));
  const sc = Math.max(1, Math.floor(60 / Math.max(rows, cols)));
  const ox = Math.floor((64 - cols * sc) / 2), oy = Math.floor((64 - rows * sc) / 2);
  for (let y = 0; y < rows; y++) for (let x = 0; x < cols; x++) {
    const ch = frame[y][x]; if (ch === "." || !pal[ch]) continue;
    ctx.fillStyle = pal[ch]; ctx.fillRect(ox + x * sc, oy + y * sc, sc, sc);
  }
}
document.getElementById("all").onclick = () => document.querySelectorAll('.part input').forEach(c => c.checked = true);
document.getElementById("none").onclick = () => document.querySelectorAll('.part input').forEach(c => c.checked = false);
document.getElementById("export").onclick = () => {
  const out = {};
  document.querySelectorAll(".card").forEach(card => {
    const name = card.dataset.animal;
    const allowed = [...card.querySelectorAll(".part input")].filter(cb => cb.checked).map(cb => cb.dataset.role);
    out[name] = allowed;
  });
  window.__parts = out;
  const blob = new Blob([JSON.stringify(out, null, 1)], { type: "application/json" });
  const a = document.createElement("a");
  a.href = URL.createObjectURL(blob);
  a.download = "animal-parts.json";
  document.body.appendChild(a); a.click(); a.remove();
  document.getElementById("status").textContent = "exported " + Object.keys(out).length + " animals";
};
</script>
</body>
</html>
'''

if __name__ == "__main__":
    main()
