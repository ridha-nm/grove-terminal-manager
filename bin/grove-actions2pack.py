#!/usr/bin/env python3
"""grove-actions2pack — convert a 2x2 Nano Banana action sheet (e.g. 2048x2048 RGBA)
into a Grove animal pack: 4 cells -> idle / working / attention / done.

- joint palette across all 4 states (crisp flat pixel colours, default 26)
- BOX downscale to 64x64 grid, scale 1 (no anti-aliased blur)
- 2-frame vertical bob per state
- automatic colour-cluster roles (main + separate colour groups like skin / hair / tail / props)
- 5 recolour variants that only touch the main colour cluster

Run: .venv/bin/python bin/grove-actions2pack.py --sheet S --name cat --label Cat --out out.json
"""
import argparse
import colorsys
import json
from collections import ChainMap
from pathlib import Path

from PIL import Image

CHARS = "0123456789abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ!@#$%^&*()-_=+[]{};:,<>?/|~"
STATES = ["idle", "working", "attention", "done"]
STATS_KEYS = STATES


def hex_of(rgb):
    return "#%02x%02x%02x" % rgb


def rgb_of(hx):
    hx = hx.lstrip("#")
    return tuple(int(hx[i:i + 2], 16) for i in (0, 2, 4))


def lum_hex(hx):
    r, g, b = [v / 255 for v in rgb_of(hx)]
    return 0.2126 * r + 0.7152 * g + 0.0722 * b


def hls_hex(hx):
    r, g, b = [v / 255 for v in rgb_of(hx)]
    return colorsys.rgb_to_hls(r, g, b)


def knockout_white(cell):
    probe = cell.resize((48, 48))
    pp = probe.load()
    opaque_n = sum(1 for y in range(48) for x in range(48) if pp[x, y][3] >= 128)
    white_n = sum(1 for y in range(48) for x in range(48) if pp[x, y][3] >= 128 and min(pp[x, y][:3]) >= 240)
    if opaque_n and white_n / opaque_n > 0.30:
        cell = cell.convert("RGBA")
        px0 = cell.load()
        w0, h0 = cell.size
        for y in range(h0):
            for x in range(w0):
                r, g, b, a = px0[x, y]
                if min(r, g, b) >= 235:
                    px0[x, y] = (r, g, b, 0)
    return cell


def cell_grid(cell, grid=64):
    """Crop sprite from a cell, BOX-resize, bottom-centre into grid x grid. Returns (RGB image, opaque mask)."""
    cell = knockout_white(cell)
    bbox = cell.getbbox()
    if bbox is None:
        return None, None
    sprite = cell.crop(bbox)
    w, h = sprite.size
    avail_h = grid - 8  # 4px bottom pad + 4px top for the bob frames
    avail_w = grid - 4
    scale = min(avail_w / w, avail_h / h)
    nw, nh = max(1, round(w * scale)), max(1, round(h * scale))
    sp = sprite.resize((nw, nh), Image.BOX)
    canvas = Image.new("RGBA", (grid, grid), (0, 0, 0, 0))
    ox = (grid - nw) // 2
    oy = grid - 4 - nh
    canvas.paste(sp, (ox, oy))
    px = canvas.load()
    opaque = [[False] * grid for _ in range(grid)]
    rgb = Image.new("RGB", (grid, grid), (0, 0, 0))
    rp = rgb.load()
    for y in range(grid):
        for x in range(grid):
            r, g, b, a = px[x, y]
            if a >= 128:
                opaque[y][x] = True
                rp[x, y] = (r, g, b)
    return rgb, opaque


def hue_name(h):
    deg = (h * 360) % 360
    names = [(15, "red"), (40, "orange"), (55, "gold"), (70, "yellow"), (160, "green"),
             (190, "teal"), (212, "cyan"), (250, "blue"), (290, "purple"), (330, "magenta"), (360, "pink")]
    for lim, nm in names:
        if deg < lim:
            return nm
    return "pink"



def cell_full(cell, grid=64):
    """Whole cell -> grid x grid (no per-frame crop/rescale) so every frame shares the same scale & baseline."""
    cell = knockout_white(cell)
    sp = cell.resize((grid, grid), Image.BOX)
    px = sp.load()
    opaque = [[False] * grid for _ in range(grid)]
    rgb = Image.new("RGB", (grid, grid), (0, 0, 0))
    rp = rgb.load()
    for y in range(grid):
        for x in range(grid):
            r, g, b, a = px[x, y]
            if a >= 128:
                opaque[y][x] = True
                rp[x, y] = (r, g, b)
    return rgb, opaque

def build_roles(palette, counts, name="", protected=None):
    protected = protected or set()
    """Cluster colour chars into semantic roles. Eyes / nose / mouth / outline / tiny details stay FIXED."""
    total = max(1, sum(counts.values()))
    rest = []
    for ch, hx in palette.items():
        if ch in protected:
            continue
        hh0, l, sq = hls_hex(hx)
        frac = counts.get(ch, 0) / total
        # protect outline + eyes + nose + mouth + dark lineart — they stay dark / unchanged always
        if l < 0.30:
            continue
        # protect whites / cream face, muzzle, belly highlights (unless that light colour IS the main body)
        deg0 = (hh0 * 360) % 360
        if l > 0.84 and frac < 0.40 and not (name == "mermaid" and 10 <= deg0 <= 45):
            continue
        if sq < 0.32 and l < 0.58:
            continue
        if frac < 0.006 and sq < 0.35:
            continue
        rest.append(ch)
    if name == "goldfish":
        # only the fish itself is recolourable — bowl, water, bubbles & highlights stay fixed
        fishy = []
        for ch in rest:
            h1, l1, s1 = hls_hex(palette[ch])
            deg = (h1 * 360) % 360
            if (deg <= 60 or deg >= 330) and not (l1 > 0.92 or (l1 > 0.84 and s1 < 0.45) or (s1 < 0.16 and l1 > 0.80)):
                fishy.append(ch)
        rest = fishy
    if not rest:
        rest = [ch for ch, hx in palette.items() if lum_hex(hx) >= 0.18]
    cream, greys, chrom = [], [], []
    for ch in rest:
        h, l, sq = hls_hex(palette[ch])
        if l > 0.92 or (l > 0.84 and sq < 0.45) or (sq < 0.16 and l > 0.80):
            cream.append(ch)
        elif sq < 0.10:
            greys.append(ch)
        else:
            chrom.append((ch, h, l, counts.get(ch, 0)))
    chrom.sort(key=lambda t: t[1])
    groups = []
    for ch, h, l, cnt in chrom:
        if groups and (h - groups[-1]["last_h"]) <= 0.035:
            g = groups[-1]
            g["chars"].append(ch); g["count"] += cnt; g["last_h"] = h; g["hsum"] += h * cnt
        else:
            groups.append({"chars": [ch], "count": cnt, "last_h": h, "hsum": h * cnt})
    if len(groups) > 1:
        first, last = groups[0], groups[-1]
        fh = first["hsum"] / max(1, first["count"])
        lh = last["hsum"] / max(1, last["count"])
        if fh + (1 - lh) <= 0.045:
            first["chars"].extend(last["chars"]); first["count"] += last["count"]; first["hsum"] += last["hsum"]
            groups.pop()
    if len(groups) == 1 and len(groups[0]["chars"]) > 4:
        items = [(ch, hls_hex(palette[ch])[0], counts.get(ch, 0)) for ch in groups[0]["chars"]]
        h0 = min(i[1] for i in items)
        h1 = max(items, key=lambda i: min(abs(i[1] - h0), 1 - abs(i[1] - h0)))[1]
        sep = min(abs(h1 - h0), 1 - abs(h1 - h0))
        if sep > 0.10:
            g0 = {"chars": [], "count": 0, "last_h": 0, "hsum": 0.0}
            g1 = {"chars": [], "count": 0, "last_h": 0, "hsum": 0.0}
            for ch, h, cnt in items:
                d0 = min(abs(h - h0), 1 - abs(h - h0))
                d1 = min(abs(h - h1), 1 - abs(h - h1))
                g = g0 if d0 <= d1 else g1
                g["chars"].append(ch); g["count"] += cnt; g["hsum"] += h * cnt
            groups = [g for g in (g0, g1) if g["chars"]]
    groups.sort(key=lambda g: -g["count"])
    kept = []
    for g in groups[:6]:
        hh0 = (g["hsum"] / max(1, g["count"])) % 1.0
        if hue_name(hh0) == "green" and (g["count"] / total) < 0.35:
            continue  # leaves / grass / small green props stay fixed
        kept.append(g)
    kept = kept[:4]
    for g in groups[4:]:
        gh = (g["hsum"] / max(1, g["count"])) % 1.0
        best = min(kept, key=lambda k: min(abs((k["hsum"] / max(1, k["count"])) % 1.0 - gh), 1 - abs((k["hsum"] / max(1, k["count"])) % 1.0 - gh)))
        best["chars"].extend(g["chars"]); best["count"] += g["count"]; best["hsum"] += g["hsum"]
    roles = {}
    used = set()

    def add_role(nm, chars):
        if not chars:
            return
        base = nm
        i = 2
        while nm in used:
            nm = base + str(i); i += 1
        used.add(nm)
        roles[nm] = chars

    for i, g in enumerate(kept):
        hh = (g["hsum"] / max(1, g["count"])) % 1.0
        hn = hue_name(hh)
        if i == 0:
            nm = "hair" if name == "mermaid" else "fur"
        elif hn == "orange":
            avg_l = sum(hls_hex(palette[c])[1] for c in g["chars"]) / len(g["chars"])
            nm = "skin" if avg_l > 0.62 else "accent"
        elif hn in ("teal", "cyan"):
            nm = "tail" if name == "mermaid" else "accent"
        elif hn in ("pink", "red", "magenta"):
            nm = "accent"
        elif hn in ("green", "gold", "yellow"):
            nm = "accent"
        else:
            nm = "accent"
        if i > 0 and nm in used:
            nm = hn
        add_role(nm, g["chars"])
    if greys:
        prim = "hair" if name == "mermaid" else "fur"
        if prim in roles:
            roles[prim] = roles[prim] + greys
        else:
            add_role(prim, greys)
    if cream:
        add_role("cream", cream)
    if name == "mermaid":
        if "accent" in roles:
            roles["tail"] = roles.get("tail", []) + roles.pop("accent")
        for k in ("teal", "blue", "cyan"):
            if k in roles:
                roles["tail"] = roles.get("tail", []) + roles.pop(k)
    if name != "mermaid" and "fur" not in roles and "hair" not in roles and roles:
        first_key = next(iter(roles))
        roles = {"fur" if first_key != "cream" else "fur": roles[first_key], **{k: v for k, v in roles.items() if k != first_key}}
    if name == "goldfish":
        # merge all hot/warm fish tones into one "fur" role (single fish colour control)
        merged = []
        for v in roles.values():
            merged.extend(v)
        roles = {"fur": list(dict.fromkeys(merged))} if merged else {}
    if not roles:
        add_role("colour", rest)
    return roles


def make_variants(palette, main_chars):
    out = {"default": {}}

    def transform(fn):
        d = {}
        for ch in main_chars:
            h, l, s = hls_hex(palette[ch])
            h, l, s = fn(h, l, s)
            rr, gg, bb = colorsys.hls_to_rgb(h % 1.0, max(0.0, min(1.0, l)), max(0.0, min(1.0, s)))
            d[ch] = hex_of((int(rr * 255), int(gg * 255), int(bb * 255)))
        return d

    out["void"] = transform(lambda h, l, s: (h + 0.55, l * 0.34, s * 0.35))
    out["cream"] = transform(lambda h, l, s: (h, l + (1 - l) * 0.55, s * 0.55))
    out["grey"] = transform(lambda h, l, s: (h, l, s * 0.1))
    out["golden"] = transform(lambda h, l, s: (0.09, min(1.0, l * 1.08 + 0.04), min(1.0, s * 1.12)))
    out["rose"] = transform(lambda h, l, s: (0.95, l, s * 0.85))
    return out


def convert_sheet(sheet_path, name, label, out_path, grid=64, max_colors=26):
    im = Image.open(sheet_path).convert("RGBA")
    W, H = im.size
    cells = [im.crop((0, 0, W // 2, H // 2)), im.crop((W // 2, 0, W, H // 2)),
             im.crop((0, H // 2, W // 2, H)), im.crop((W // 2, H // 2, W, H))]
    canvases = []
    for st, cell in zip(STATES, cells):
        rgb, mask = cell_grid(cell, grid)
        if rgb is None or not any(any(r) for r in mask):
            raise SystemExit(f"{name}: empty cell for state {st}")
        canvases.append((st, rgb, mask))
    # joint colour quantisation over all four states
    big = Image.new("RGB", (grid * 4, grid), (0, 0, 0))
    for i, (st, rgb, mask) in enumerate(canvases):
        big.paste(rgb, (i * grid, 0))
    q = big.quantize(colors=max_colors, method=Image.MEDIANCUT)
    qp = q.load()
    qpal = q.getpalette()
    used_counts = {}
    for i, (st, rgb, mask) in enumerate(canvases):
        for y in range(grid):
            for x in range(grid):
                if mask[y][x]:
                    idx = qp[i * grid + x, y]
                    used_counts[idx] = used_counts.get(idx, 0) + 1
    idx_char = {}
    palette = {}
    counts = {}
    for i, idx in enumerate(sorted(used_counts, key=lambda k: -used_counts[k])):
        ch = CHARS[i]
        idx_char[idx] = ch
        palette[ch] = hex_of(tuple(qpal[idx * 3: idx * 3 + 3]))
        counts[ch] = used_counts[idx]

    def blank_row():
        return "." * grid

    def shifted(rows, dy):
        if dy < 0:
            return rows[-dy:] + [blank_row()] * (-dy)
        if dy > 0:
            return [blank_row()] * dy + rows[:-dy]
        return list(rows)

    frames = {}
    for i, (st, rgb, mask) in enumerate(canvases):
        rows = []
        for y in range(grid):
            row = []
            for x in range(grid):
                row.append(idx_char[qp[i * grid + x, y]] if mask[y][x] else ".")
            rows.append("".join(row))
        top_margin = 0
        while top_margin < grid and all(ch == "." for ch in rows[top_margin]):
            top_margin += 1
        bot_margin = 0
        while bot_margin < grid and all(ch == "." for ch in rows[grid - 1 - bot_margin]):
            bot_margin += 1
        if top_margin >= 2:
            frames[st] = [rows, shifted(rows, -2)]
        elif bot_margin >= 2:
            frames[st] = [rows, shifted(rows, 2)]
        else:
            frames[st] = [rows]
    roles = build_roles(palette, counts, name)
    main_chars = roles.get("hair") or roles.get("fur") or (next(iter(roles.values())) if roles else [])
    pack = {
        "name": name,
        "label": label,
        "scale": 1,
        "frameMs": 420,
        "palette": palette,
        "roles": roles,
        "variants": {},
        "frames": frames,
    }
    Path(out_path).write_text(json.dumps(pack, indent=1))
    return pack



def convert_sheet_4x4(sheet_path, name, label, out_path, grid=64, max_colors=36):
    """4 cols x 4 rows sheet: rows = idle/working/attention/done, cols = 4 animation frames."""
    im = Image.open(sheet_path).convert("RGBA")
    W, H = im.size
    cw, ch = W // 4, H // 4
    canvases = []  # (state, frame_idx, rgb, mask)
    for r, st in enumerate(STATES):
        for c in range(4):
            cell = im.crop((c * cw, r * ch, c * cw + cw, r * ch + ch))
            rgb, mask = cell_full(cell, grid)
            if rgb is None or not any(any(row) for row in mask):
                raise SystemExit(f"{name}: empty cell state {st} frame {c}")
            canvases.append((st, c, rgb, mask))
    big = Image.new("RGB", (grid * len(canvases), grid), (0, 0, 0))
    for i, (st, c, rgb, mask) in enumerate(canvases):
        big.paste(rgb, (i * grid, 0))
    q = big.quantize(colors=max_colors, method=Image.MEDIANCUT)
    qp = q.load()
    qpal = q.getpalette()
    used_counts = {}
    for i, (st, c, rgb, mask) in enumerate(canvases):
        for y in range(grid):
            for x in range(grid):
                if mask[y][x]:
                    idx = qp[i * grid + x, y]
                    used_counts[idx] = used_counts.get(idx, 0) + 1
    idx_char = {}
    palette = {}
    counts = {}
    for i, idx in enumerate(sorted(used_counts, key=lambda k: -used_counts[k])):
        chx = CHARS[i]
        idx_char[idx] = chx
        palette[chx] = hex_of(tuple(qpal[idx * 3: idx * 3 + 3]))
        counts[chx] = used_counts[idx]
    frames = {st: [] for st in STATES}
    for i, (st, c, rgb, mask) in enumerate(canvases):
        rows = []
        for y in range(grid):
            row = []
            for x in range(grid):
                row.append(idx_char[qp[i * grid + x, y]] if mask[y][x] else ".")
            rows.append("".join(row))
        frames[st].append(rows)
    # boundary pixels are NOT duplicated any more: freezing a colour because it touches the silhouette
    # also froze fur-coloured edge pixels -> blotchy recolours. Dark/grey/light feature colours are
    # already excluded from roles by build_roles, so outlines/eyes/nose/mouth stay original while
    # recolouring a role changes all of its pixels consistently.
    boundary_src = {}
    roles = build_roles(palette, counts, name, set(boundary_src.values()))
    main_chars = roles.get("hair") or roles.get("fur") or (next(iter(roles.values())) if roles else [])
    pack = {
        "name": name, "label": label, "scale": 1, "frameMs": 420,
        "palette": palette, "roles": roles,
        "variants": {},
        "frames": frames,
    }
    Path(out_path).write_text(json.dumps(pack, indent=1))
    return pack


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--sheet", required=True)
    ap.add_argument("--name", required=True)
    ap.add_argument("--label", required=True)
    ap.add_argument("--out", required=True)
    ap.add_argument("--grid", type=int, default=64)
    ap.add_argument("--max-colors", type=int, default=26)
    ap.add_argument("--layout", default="2x2")
    a = ap.parse_args()
    if a.layout == "4x4":
        p = convert_sheet_4x4(a.sheet, a.name, a.label, a.out, a.grid, a.max_colors if a.max_colors != 26 else 36)
    else:
        p = convert_sheet(a.sheet, a.name, a.label, a.out, a.grid, a.max_colors)
    print(f"{p['name']}: {len(p['palette'])} colours, roles {list(p['roles'])}, frames {[(k, len(v)) for k, v in p['frames'].items()]}")


if __name__ == "__main__":
    main()
