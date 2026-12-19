#!/usr/bin/env python3
"""grove-showcase — build showcase.html: all themes, animal packs, variants and colours in one page.
Run from the repo root:  python3 bin/grove-showcase.py
Reads ~/.grove/animals/*.json + the THEMES / built-in critter from app/scene.html.
"""
import json
import subprocess
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent


def extract_js():
    js = r'''
const fs = require("fs");
const s = fs.readFileSync(process.argv[1], "utf8");
function grab(name) {
  const start = s.indexOf("const " + name + " = ");
  if (start < 0) return null;
  let i = s.indexOf("=", start) + 1;
  while (s[i] === " ") i++;
  const open = s[i], close = open === "{" ? "}" : "]";
  let depth = 0, inStr = null, esc = false;
  for (let j = i; j < s.length; j++) {
    const c = s[j];
    if (inStr) { if (esc) esc = false; else if (c === "\\") esc = true; else if (c === inStr) inStr = null; continue; }
    if (c === '"' || c === "'" || c === "`") { inStr = c; continue; }
    if (c === open) depth++;
    else if (c === close) { depth--; if (depth === 0) {
      const src = s.slice(i, j + 1);
      return (new Function("const CRITTER_ROWS = []; const CRITTER_COLORS = {}; return (" + src + ");"))();
    } }
  }
  return null;
}
const out = { themes: grab("THEMES"), critter: grab("BUILTIN_CRITTER"), critterRows: grab("CRITTER_ROWS"), critterColors: grab("CRITTER_COLORS") };
console.log(JSON.stringify(out));
'''
    res = subprocess.run(["node", "-e", js, str(REPO / "app" / "scene.html")], capture_output=True, text=True)
    if res.returncode != 0:
        raise SystemExit("node extract failed: " + res.stderr[:400])
    return json.loads(res.stdout)


def main():
    data = extract_js()
    # built-in critter pack (needs rows from scene.html)
    cr = {
        "name": "critter", "label": "Sprout Critter", "scale": 3, "frameMs": 220,
        "palette": data["critterColors"],
        "roles": {"ears": ["l", "d"], "body": ["o", "h", "s"], "eyes": ["e", "w"], "blush": ["p"]},
        "variants": {
            "default": {"l": "#8ede79", "d": "#3fa35b"},
            "pink": {"l": "#ff9fc4", "d": "#d05a8a"},
            "amber": {"l": "#ffd06b", "d": "#d68a2e"},
            "sky": {"l": "#8fd3ff", "d": "#4a86c9"},
            "violet": {"l": "#c9a6ff", "d": "#855ee0"},
        },
        "frames": {s: [data["critterRows"]] for s in ("idle", "working", "attention", "done")},
    }
    packs = {"critter": cr}
    adir = Path.home() / ".grove" / "animals"
    for f in sorted(adir.glob("*.json")):
        try:
            p = json.loads(f.read_text())
            if p.get("name"):
                packs[p["name"]] = p
        except Exception:
            pass
    theme_desc = {
        "garden": ("GARDEN", "cozy twilight farm — hills, fireflies, wildflowers"),
        "ocean": ("OCEAN", "underwater — light rays, rising bubbles, sand"),
        "cozy": ("COZY", "warm living room — plank wall, window, floorboards"),
        "wild": ("MEADOW", "sunset pocket-creature meadow"),
        "space": ("SPACE", "moon base — ringed planet, stars, regolith"),
    }
    themes = []
    for key, t in data["themes"].items():
        label, desc = theme_desc.get(key, (t.get("label", key), ""))
        themes.append({
            "key": key, "label": label, "desc": desc,
            "sky": t.get("sky", []), "ground": t.get("ground", ""), "groundLight": t.get("groundLight", ""),
            "groundDark": t.get("groundDark", ""), "plot": t.get("plot", ""), "plotEdge": t.get("plotEdge", ""),
            "plotTop": t.get("plotTop", ""), "working": t.get("working", ""), "attention": t.get("attention", ""),
            "done": t.get("done", ""), "idle": t.get("idle", ""), "defaultAnimal": t.get("defaultAnimal", "critter"),
        })
    html = TEMPLATE
    html = html.replace("__PACKS__", json.dumps(list(packs.values())))
    html = html.replace("__THEMES__", json.dumps(themes))
    out = REPO / "showcase.html"
    out.write_text(html)
    print(f"wrote {out} — {len(themes)} themes, {len(packs)} animals")


TEMPLATE = r'''<!doctype html>
<html>
<head>
<meta charset="utf-8">
<title>Pixel Grove — showcase</title>
<style>
  * { box-sizing: border-box; }
  body { margin: 0; background: #0f1330; color: #ffe9c9; font-family: ui-monospace, "SF Mono", Menlo, monospace; padding: 22px 26px 60px; }
  h1 { font-size: 22px; letter-spacing: 6px; margin: 0 0 4px; }
  .sub { color: #9b90c4; font-size: 11px; margin-bottom: 24px; }
  h2 { font-size: 14px; letter-spacing: 3px; color: #c9a6ff; margin: 30px 0 12px; border-bottom: 2px solid #2c2a52; padding-bottom: 6px; }
  .themes { display: grid; grid-template-columns: repeat(auto-fill, minmax(260px, 1fr)); gap: 14px; }
  .theme { border: 2px solid #3d3766; background: #141730; }
  .theme .banner { height: 64px; }
  .theme .body { padding: 10px 12px 12px; }
  .theme .name { font-size: 13px; font-weight: 800; letter-spacing: 2px; }
  .theme .desc { font-size: 10px; color: #9b90c4; margin: 3px 0 8px; }
  .chips { display: flex; flex-wrap: wrap; gap: 4px; }
  .chip { width: 18px; height: 18px; border: 1px solid #00000066; }
  .legend { font-size: 9px; color: #77719e; margin-top: 6px; }
  .animals { display: grid; grid-template-columns: repeat(auto-fill, minmax(560px, 1fr)); gap: 16px; }
  .pack { border: 2px solid #3d3766; background: #191b3d; padding: 12px 14px 14px; }
  .pack h3 { margin: 0 0 2px; font-size: 14px; letter-spacing: 1px; }
  .meta { font-size: 9px; color: #9b90c4; margin-bottom: 8px; }
  select { background: #0f1330; color: #ffe9c9; border: 2px solid #3d3766; font: 600 11px ui-monospace, Menlo, monospace; padding: 4px 6px; margin-bottom: 8px; }
  .states { display: flex; gap: 10px; flex-wrap: wrap; }
  .state { text-align: center; }
  .state canvas { display: block; background: #0c0f24; image-rendering: pixelated; border: 2px solid #2c2a52; }
  .state span { display: block; font-size: 8px; letter-spacing: 1.5px; color: #9b90c4; margin-top: 3px; }
  .roles { margin-top: 10px; font-size: 9px; }
  .role { display: flex; align-items: center; gap: 6px; margin-top: 4px; }
  .role .rname { width: 62px; color: #c9b6e4; letter-spacing: 1px; text-transform: uppercase; }
  .variants { margin-top: 8px; font-size: 9px; color: #9b90c4; }
  .variants b { color: #e9dff7; }
</style>
</head>
<body>
<h1>PIXEL GROVE</h1>
<div class="sub">all themes, animals, variants and colours — animated preview. Hover/dropdown to switch variants. Dropdown choices mirror what the in-app EDIT panel sets.</div>
<h2>THEMES</h2>
<div class="themes" id="themes"></div>
<h2>ANIMALS</h2>
<div class="animals" id="animals"></div>
<script>
"use strict";
const PACKS = __PACKS__;
const THEMES = __THEMES__;
const STATES = [["idle","IDLE"],["working","WORKING"],["attention","NEEDS YOU"],["done","DONE"]];
const ZOOM = 5;

function hex(c){ if (!c) return ""; return c; }
function lerp(a,b,t){ return a + (b-a)*t; }

// themes
const themesEl = document.getElementById("themes");
for (const t of THEMES) {
  const el = document.createElement("div"); el.className = "theme";
  const ban = document.createElement("div"); ban.className = "banner";
  ban.style.background = "linear-gradient(180deg," + t.sky.join(",") + ")";
  ban.style.borderBottom = "6px solid " + t.ground;
  el.appendChild(ban);
  const body = document.createElement("div"); body.className = "body";
  body.innerHTML = `<div class="name">${t.label}</div><div class="desc">${t.desc} · default animal: ${t.defaultAnimal}</div>`;
  const chips = document.createElement("div"); chips.className = "chips";
  for (const c of [t.ground, t.groundLight, t.groundDark, t.plot, t.plotEdge, t.plotTop]) {
    const s = document.createElement("div"); s.className = "chip"; s.style.background = c; s.title = c; chips.appendChild(s);
  }
  body.appendChild(chips);
  const legend = document.createElement("div"); legend.className = "legend";
  legend.innerHTML = "state colours: working / needs you / done / idle";
  body.appendChild(legend);
  const chips2 = document.createElement("div"); chips2.className = "chips";
  for (const c of [t.working, t.attention, t.done, t.idle]) {
    const s = document.createElement("div"); s.className = "chip"; s.style.background = c; s.title = c; chips2.appendChild(s);
  }
  body.appendChild(chips2);
  el.appendChild(body);
  themesEl.appendChild(el);
}

function drawFrame(ctx, grid, palette, cx, cy, scale) {
  const rows = grid.length, gw = Math.max(...grid.map(r => r.length));
  const ox = Math.round(cx - gw * scale / 2), oy = Math.round(cy - rows * scale / 2);
  for (let r = 0; r < rows; r++) {
    const line = grid[r];
    for (let c = 0; c < line.length; c++) {
      const ch = line[c];
      if (ch === "." || ch === " ") continue;
      const col = palette[ch];
      if (!col) continue;
      ctx.fillStyle = col;
      ctx.fillRect(ox + c * scale, oy + r * scale, scale, scale);
    }
  }
}

const animalsEl = document.getElementById("animals");
const cards = [];
for (const p of PACKS) {
  const card = document.createElement("div"); card.className = "pack";
  const gw = Math.max(...Object.values(p.frames).flat().flatMap(g => g.map(r => r.length)));
  const gh = Math.max(...Object.values(p.frames).flat().map(g => g.length));
  card.innerHTML = `<h3>${p.label || p.name} <span style="color:#77719e;font-size:10px">(${p.name})</span></h3>
    <div class="meta">grid ${gw}×${gh} · scale ${p.scale || 3} · ${p.frameMs || 220}ms/frame · states: ${STATES.map(([s])=> (p.frames[s]||[]).length + " " + s).join(", ")}</div>`;
  const sel = document.createElement("select");
  const vnames = Object.keys(p.variants || {});
  if (!vnames.length) vnames.push("default");
  for (const n of vnames) { const o = document.createElement("option"); o.value = n; o.textContent = "variant: " + n; sel.appendChild(o); }
  card.appendChild(sel);
  const states = document.createElement("div"); states.className = "states";
  card.appendChild(states);
  const zoom = Math.max(1, Math.min(8, Math.floor(132 / Math.max(gw, gh))));
  const cw = Math.max(110, gw * zoom + 12), ch = Math.max(110, gh * zoom + 12);
  const canvases = [];
  for (const [st, label] of STATES) {
    const wrap = document.createElement("div"); wrap.className = "state";
    const cv = document.createElement("canvas"); cv.width = cw; cv.height = ch;
    cv.style.width = (cw * 1.15) + "px"; cv.style.height = (ch * 1.15) + "px";
    wrap.appendChild(cv);
    const sp = document.createElement("span"); sp.textContent = label; wrap.appendChild(sp);
    states.appendChild(wrap);
    canvases.push({ cv, st, zoom });
  }
  const roles = document.createElement("div"); roles.className = "roles";
  card.appendChild(roles);
  const variants = document.createElement("div"); variants.className = "variants";
  variants.innerHTML = "<b>variants:</b> " + vnames.join(", ");
  card.appendChild(variants);
  function renderRoles() {
    roles.innerHTML = "";
    const v = (p.variants || {})[sel.value] || {};
    for (const [role, chars] of Object.entries(p.roles || {})) {
      const row = document.createElement("div"); row.className = "role";
      const nm = document.createElement("div"); nm.className = "rname"; nm.textContent = role; row.appendChild(nm);
      const chips = document.createElement("div"); chips.className = "chips";
      for (const ch of chars) {
        const col = v[ch] || p.palette[ch];
        const s = document.createElement("div"); s.className = "chip"; s.style.background = col; s.title = ch + " " + col; chips.appendChild(s);
      }
      row.appendChild(chips);
      roles.appendChild(row);
    }
    if (!Object.keys(p.roles || {}).length) roles.innerHTML = '<span style="color:#77719e">no roles</span>';
  }
  sel.addEventListener("change", renderRoles);
  renderRoles();
  animalsEl.appendChild(card);
  cards.push({ p, sel, canvases });
}

const s0 = performance.now();
function tick(ts) {
  requestAnimationFrame(tick);
  const t = Math.max(0, ts - s0) / 1000;
  for (const { p, sel, canvases } of cards) {
    const palette = Object.assign({}, p.palette);
    const v = (p.variants || {})[sel.value];
    if (v) Object.assign(palette, v);
    for (const { cv, st, zoom } of canvases) {
      const ctx = cv.getContext("2d");
      ctx.clearRect(0, 0, cv.width, cv.height);
      for (let y = 0; y < cv.height; y += 10) for (let x = 0; x < cv.width; x += 10) {
        ctx.fillStyle = ((x + y) / 10) % 2 ? "#111430" : "#0c0f24";
        ctx.fillRect(x, y, 10, 10);
      }
      const fr = p.frames[st] || p.frames.idle;
      if (!fr || !fr.length) continue;
      const n = fr.length;
      const i = ((Math.floor((t * 1000) / (p.frameMs || 220)) % n) + n) % n;
      drawFrame(ctx, fr[i], palette, cv.width / 2, cv.height / 2, zoom);
    }
  }
}
requestAnimationFrame(tick);
</script>
</body>
</html>
'''

if __name__ == "__main__":
    main()
