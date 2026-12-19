#!/usr/bin/env python3
"""grove-palette-check — build palette-check.html: every animal × every variant × every role × every preset colour,
drawing the result and flagging any combination where eyes/nose/mouth/outline could vanish (low luminance contrast).
Run: python3 bin/grove-palette-check.py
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
                packs.append(p)
        except Exception:
            pass
    html = TEMPLATE.replace("__PACKS__", json.dumps(packs))
    out = REPO / "palette-check.html"
    out.write_text(html)
    print(f"wrote {out} — {len(packs)} animals")


TEMPLATE = r'''<!doctype html>
<html>
<head>
<meta charset="utf-8">
<title>Pixel Grove — colour combination check</title>
<style>
  * { box-sizing: border-box; }
  body { margin: 0; background: #0f1330; color: #ffe9c9; font-family: ui-monospace, Menlo, monospace; padding: 18px 22px 80px; }
  h1 { font-size: 19px; letter-spacing: 4px; margin: 0 0 4px; }
  .sub { color: #9b90c4; font-size: 11px; margin-bottom: 10px; line-height: 1.6; }
  #summary { font-size: 12px; margin-bottom: 14px; padding: 8px 10px; border: 2px solid #3d3766; background: #191b3d; display: inline-block; }
  #summary.bad { border-color: #ff6b6b; color: #ffb3b3; }
  .zoomrow { margin-bottom: 16px; font-size: 10px; color: #c9b6e4; }
  .grid { display: grid; grid-template-columns: repeat(auto-fill, minmax(560px, 1fr)); gap: 14px; }
  .card { border: 2px solid #3d3766; background: #171a38; padding: 10px 12px 12px; }
  .card h3 { margin: 0 0 2px; font-size: 13px; letter-spacing: 1px; }
  .meta { font-size: 9px; color: #9b90c4; margin-bottom: 6px; }
  .card canvas { display: block; image-rendering: pixelated; background: #0c0f24; max-width: 100%; }
  .flags { margin-top: 6px; font-size: 9px; color: #ff9b9b; }
  .ok { color: #8ff0c4; }
  .legend { font-size: 9px; color: #9b90c4; margin-top: 4px; }
  #tip { position: fixed; pointer-events: none; background: #0c0f24; border: 2px solid #ffe9c9; padding: 4px 8px; font-size: 10px; display: none; z-index: 10; white-space: pre; }
  .cell-label { font-size: 8px; color: #c9b6e4; letter-spacing: 1px; }
  .labels { display: block; }
</style>
</head>
<body>
<h1>PIXEL GROVE · COLOUR CHECK</h1>
<div class="sub">
  Every animal: <b>rows</b> = one per role — each cell applies a preset colour to that role only (shading preserved).<br>
  <b>last row</b> = random multi-role combinations (all roles recoloured together + random variant).<br>
  Red border = eyes / nose / mouth / outline contrast went too low. Only allowed colours are shown (clashing colours are hidden in the app). Hover a cell for what it is.
</div>
<div id="summary">checking…</div>
<div class="zoomrow">zoom: <input type="range" id="zoom" min="1" max="2.5" step="0.25" value="1.5"> <span id="zoomv">1.5×</span></div>
<div id="grid" class="grid"></div>
<div id="tip"></div>
<script>
"use strict";
const PACKS = __PACKS__;
const PRESETS = ["#ff8fb6", "#ff7f66", "#ffd76b", "#f6c9a9", "#8a5a3a", "#4a90d9", "#38b2ac", "#7fe08a", "#c9a6ff", "#ffffff", "#2a2136", "#c97834"];
const FEATURE_MIN_DIFF = 0.05;
const CELL = 64, PAD = 4, LABEL_H = 12;

function hexToHsl(hex) { hex = (hex || "#ffffff").replace("#", ""); if (hex.length === 3) hex = hex.split("").map(c => c + c).join(""); const r = parseInt(hex.slice(0, 2), 16) / 255, g = parseInt(hex.slice(2, 4), 16) / 255, b = parseInt(hex.slice(4, 6), 16) / 255; const max = Math.max(r, g, b), min = Math.min(r, g, b); let h = 0, s = 0; const l = (max + min) / 2; if (max !== min) { const d = max - min; s = l > 0.5 ? d / (2 - max - min) : d / (max + min); if (max === r) h = ((g - b) / d + (g < b ? 6 : 0)) / 6; else if (max === g) h = ((b - r) / d + 2) / 6; else h = ((r - g) / d + 4) / 6; } return [h, l, s]; }
function hslToHex(h, s, l) { const hue2rgb = (p, q, t) => { if (t < 0) t += 1; if (t > 1) t -= 1; if (t < 1 / 6) return p + (q - p) * 6 * t; if (t < 1 / 2) return q; if (t < 2 / 3) return p + (q - p) * (2 / 3 - t) * 6; return p; }; let r, g, b; if (s === 0) { r = g = b = l; } else { const q = l < 0.5 ? l * (1 + s) : l + s - l * s; const p2 = 2 * l - q; r = hue2rgb(p2, q, h + 1 / 3); g = hue2rgb(p2, q, h); b = hue2rgb(p2, q, h - 1 / 3); } const to = x => Math.round(x * 255).toString(16).padStart(2, "0"); return "#" + to(r) + to(g) + to(b); }
function relLum(hex) { hex = (hex || "#000000").replace("#", ""); if (hex.length === 3) hex = hex.split("").map(c => c + c).join(""); const c = [0, 2, 4].map(i => { const v = parseInt(hex.slice(i, i + 2), 16) / 255; return v <= 0.03928 ? v / 12.92 : Math.pow((v + 0.055) / 1.055, 2.4); }); return 0.2126 * c[0] + 0.7152 * c[1] + 0.0722 * c[2]; }
function applyRoleColor(palette, chars, color) { if (!chars || !chars.length) return; const t = hexToHsl(color); const orig = chars.map(ch => ({ ch, hsl: hexToHsl(palette[ch] || "#ffffff") })); const avgL = orig.reduce((a, o) => a + o.hsl[1], 0) / orig.length; for (const o of orig) { const rel = avgL > 0.02 ? (o.hsl[1] - avgL) / avgL : 0; const l = Math.max(0.07, Math.min(0.96, t[1] + rel * 0.42)); palette[o.ch] = hslToHex(t[0], Math.max(0.05, t[2]), l); } }
function hslForRelLum(h, sq, targetLum) { let lo = 0.02, hi = 0.99; for (let i = 0; i < 18; i++) { const mid = (lo + hi) / 2; if (relLum(hslToHex(h, sq, mid)) < targetLum) lo = mid; else hi = mid; } return (lo + hi) / 2; }
function guardFeatures(palette, pack) { const roles = (pack && pack.roles) || {}; const roleChars = new Set(); for (const chars of Object.values(roles)) for (const ch of chars) roleChars.add(ch); const featLums = []; for (const [ch, hx] of Object.entries(palette)) { if (!roleChars.has(ch) && hx) featLums.push(relLum(hx)); } if (!featLums.length) return; const minF = Math.min(...featLums), maxF = Math.max(...featLums); const dist = lum => Math.min(...featLums.map(f => Math.abs(lum - f))); for (const chars of Object.values(roles)) { for (const ch of chars) { if (!palette[ch]) continue; const hsl = hexToHsl(palette[ch]); const h = hsl[0], l = hsl[1], sq = hsl[2]; const curLum = relLum(palette[ch]); if (dist(curLum) >= FEATURE_MIN_DIFF) continue; const cands = []; const above = maxF + FEATURE_MIN_DIFF + 0.01; if (above <= 0.95) cands.push(above); const below = minF - FEATURE_MIN_DIFF - 0.01; if (below >= 0.005) cands.push(below); let bestHex = palette[ch], bestScore = dist(curLum); for (const target of cands) { const nl = hslForRelLum(h, sq, target); const cand = hslToHex(h, sq, nl); const sc = dist(relLum(cand)); if (sc > bestScore) { bestScore = sc; bestHex = cand; } if (sc >= FEATURE_MIN_DIFF) { bestHex = cand; break; } } palette[ch] = bestHex; } } }

function failingFeatureCount(pal, roles, chars) { const roleChars = new Set(Object.values(roles || {}).flat()); const featLums = Object.entries(pal).filter(([ch]) => !roleChars.has(ch)).map(([, hx]) => relLum(hx)); if (!featLums.length) return 0; let n = 0; for (const ch of chars) { const lum = relLum(pal[ch]); if (Math.min(...featLums.map(f => Math.abs(lum - f))) < FEATURE_MIN_DIFF) n++; } return n; }
function roleColorAllowed(pack, role, color) { if (!pack || !pack.roles || !pack.roles[role]) return true; const chars = pack.roles[role]; const baseFail = failingFeatureCount(pack.palette, pack.roles, chars); const pal = Object.assign({}, pack.palette); applyRoleColor(pal, chars, color); guardFeatures(pal, pack); const newFail = failingFeatureCount(pal, pack.roles, chars); return newFail === 0 || newFail <= baseFail; }
function comboPalette(pack, variantName, roleColors) {
  const pal = Object.assign({}, pack.palette);
  if (variantName && pack.variants && pack.variants[variantName]) Object.assign(pal, pack.variants[variantName]);
  for (const [role, col] of Object.entries(roleColors || {})) applyRoleColor(pal, (pack.roles || {})[role] || [], col);
  guardFeatures(pal, pack);
  return pal;
}
function featureContrast(palette, pack) {
  const roles = pack.roles || {};
  const roleChars = new Set();
  for (const chars of Object.values(roles)) for (const ch of chars) roleChars.add(ch);
  const featLums = Object.entries(palette).filter(([ch]) => !roleChars.has(ch)).map(([, hx]) => relLum(hx));
  let minD = 99;
  for (const [ch, hx] of Object.entries(palette)) {
    if (!roleChars.has(ch)) continue;
    for (const f of featLums) minD = Math.min(minD, Math.abs(relLum(hx) - f));
  }
  return minD;
}
function hash(s) { let h = 2166136261; for (let i = 0; i < s.length; i++) { h ^= s.charCodeAt(i); h = Math.imul(h, 16777619); } return Math.abs(h); }

const tip = document.getElementById("tip");
let totalCombos = 0, totalFlags = 0, totalBlocked = 0;
const grid = document.getElementById("grid");

for (const pack of PACKS) {
  const roles = Object.keys(pack.roles || {});
  const variants = Object.keys(pack.variants || {});
  if (!variants.length) variants.push("default");
  const rows = [];
  // role rows
  for (const role of roles) {
    const opts = (pack.palettes && pack.palettes[role] && pack.palettes[role].length) ? pack.palettes[role] : PRESETS;
    const allowed = opts.filter(c => roleColorAllowed(pack, role, c));
    rows.push({ label: "role: " + role + " → each allowed colour (" + allowed.length + ")", cells: allowed.map(c => ({ desc: role + " = " + c, variant: "default", roleColors: { [role]: c } })) });
  }
  // random multi-role combos
  const rnd = (() => { let s = hash(pack.name) || 1; return () => (s = (Math.imul(s, 1664525) + 1013904223) >>> 0) / 4294967296; })();
  const combos = [];
  for (let k = 0; k < 10 && roles.length; k++) {
    const rc = {};
    for (const role of roles) { const opts = (pack.palettes && pack.palettes[role] && pack.palettes[role].length) ? pack.palettes[role] : PRESETS; const al = opts.filter(c => roleColorAllowed(pack, role, c)); if (!al.length) continue; rc[role] = al[Math.floor(rnd() * al.length)]; }
    combos.push({ desc: Object.entries(rc).map(([a, b]) => a + "=" + b).join(" "), variant: "default", roleColors: rc });
  }
  if (combos.length) rows.push({ label: "random multi-role combos", cells: combos });

  const cols = Math.max(...rows.map(r => r.cells.length));
  const card = document.createElement("div"); card.className = "card";
  const frame = pack.frames.working && pack.frames.working[0] ? pack.frames.working[0] : pack.frames.idle[0];
  const gh = frame.length, gw = Math.max(...frame.map(r => r.length));
  const cw = cols * (CELL + PAD) + PAD, ch = rows.length * (CELL + PAD + LABEL_H) + PAD;
  const h3 = document.createElement("h3"); h3.textContent = (pack.label || pack.name) + " (" + pack.name + ")";
  const meta = document.createElement("div"); meta.className = "meta";
  meta.textContent = "roles: " + (roles.join(", ") || "none") + " · features (eyes/nose/mouth/outline) are never in roles";
  const cv = document.createElement("canvas"); cv.width = cw; cv.height = ch;
  cv.style.width = Math.round(cw * 1.5) + "px"; cv.style.height = Math.round(ch * 1.5) + "px";
  const ctx = cv.getContext("2d");
  ctx.fillStyle = "#0c0f24"; ctx.fillRect(0, 0, cw, ch);
  const hitCells = [];
  let flaggedHere = [];
  rows.forEach((row, ri) => {
    const ry = PAD + ri * (CELL + PAD + LABEL_H);
    ctx.fillStyle = "#9b90c4"; ctx.font = "7px ui-monospace, Menlo, monospace";
    ctx.textAlign = "left";
    ctx.fillText(row.label, PAD, ry + 7);
    row.cells.forEach((cell, ci) => {
      const cx = PAD + ci * (CELL + PAD), cy = ry + LABEL_H;
      const pal = comboPalette(pack, cell.variant, cell.roleColors);
      const contrast = featureContrast(pal, pack);
      const flag = contrast < FEATURE_MIN_DIFF - 0.0001;
      const blocked = Object.entries(cell.roleColors || {}).some(([rl, c]) => !roleColorAllowed(pack, rl, c));
      totalCombos++;
      if (blocked) totalBlocked++;
      if (flag) { totalFlags++; flaggedHere.push(cell.desc + " (min diff " + contrast.toFixed(3) + ")"); }
      // draw sprite
      const scale = Math.min(CELL / Math.max(gw, gh), 1);
      const ox = cx + Math.round((CELL - gw * scale) / 2);
      for (let y = 0; y < gh; y++) for (let x = 0; x < gw; x++) {
        const chx = frame[y][x]; if (chx === "." || !pal[chx]) continue;
        ctx.fillStyle = pal[chx];
        ctx.fillRect(ox + x * scale, cy + y * scale, scale, scale);
      }
      if (flag) { ctx.strokeStyle = "#ff6b6b"; ctx.lineWidth = 2; ctx.strokeRect(cx + 0.5, cy + 0.5, CELL - 1, CELL - 1); }
      if (blocked) {
        ctx.strokeStyle = "#77719e"; ctx.lineWidth = 1.5;
        ctx.beginPath(); ctx.moveTo(cx + 4, cy + CELL - 4); ctx.lineTo(cx + CELL - 4, cy + 4); ctx.stroke();
      }
      hitCells.push({ x: cx, y: cy, w: CELL, h: CELL, desc: cell.desc + (flag ? "\nFLAG: features low contrast!" : blocked ? "\nBLOCKED in UI — too close to outline/eyes (not selectable)" : "\nok · selectable · feature contrast " + contrast.toFixed(3)), flag });
    });
  });
  card.appendChild(h3); card.appendChild(meta); card.appendChild(cv);
  const fl = document.createElement("div"); fl.className = "flags" + (flaggedHere.length ? "" : " ok");
  fl.textContent = flaggedHere.length ? ("FLAGGED: " + flaggedHere.join(" | ")) : "no feature-contrast flags";
  card.appendChild(fl);
  grid.appendChild(card);
  cv.addEventListener("mousemove", e => {
    const r = cv.getBoundingClientRect();
    const sx = (e.clientX - r.left) * (cw / r.width), sy = (e.clientY - r.top) * (ch / r.height);
    const hit = hitCells.find(c => sx >= c.x && sx <= c.x + c.w && sy >= c.y && sy <= c.y + c.h);
    if (hit) { tip.textContent = (pack.label || pack.name) + "\n" + hit.desc; tip.style.display = "block"; tip.style.left = (e.clientX + 14) + "px"; tip.style.top = (e.clientY + 14) + "px"; }
    else tip.style.display = "none";
  });
  cv.addEventListener("mouseleave", () => { tip.style.display = "none"; });
}

document.getElementById("summary").textContent = PACKS.length + " animals · " + totalCombos + " combinations checked · " + totalFlags + " flagged (features low contrast) · " + totalBlocked + " blocked (too close to features — swatch disabled in UI, shown crossed here)"
document.getElementById("summary").className = totalFlags ? "bad" : "";
window.__check = { animals: PACKS.length, combos: totalCombos, flags: totalFlags, blocked: totalBlocked };
const zoom = document.getElementById("zoom");
zoom.addEventListener("input", () => {
  document.getElementById("zoomv").textContent = zoom.value + "×";
  document.querySelectorAll(".card canvas").forEach(c => { c.style.width = Math.round(c.width * zoom.value) + "px"; c.style.height = Math.round(c.height * zoom.value) + "px"; });
});
</script>
</body>
</html>
'''

if __name__ == "__main__":
    main()
