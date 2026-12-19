#!/usr/bin/env python3
"""grove-sheet2pack — convert a SpriteCook spritesheet / sprite PNG into a Grove animal pack JSON.

Run with the repo venv (Pillow):  .venv/bin/python bin/grove-sheet2pack.py ...

Examples
  # animated cat sheet: 6 frames 72x72 -> 24x24 grid, scale 2
  .venv/bin/python bin/grove-sheet2pack.py --sheet generated/cat-sc/idle.png \
      --frame-w 72 --frame-h 72 --frames 6 --grid 24 --scale 2 --name cat --label Cat --out /tmp/cat.json
  # static dog sprite 64x64 -> 16x16 grid, scale 3
  .venv/bin/python bin/grove-sheet2pack.py --sprite generated/dog-sc/sprite.png \
      --grid 16 --scale 3 --name dog --label Dog --out /tmp/dog.json
"""
import argparse
import colorsys
import json
from collections import Counter
from pathlib import Path

from PIL import Image

CHARS = "0123456789abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ"


def load_frames(a):
    if a.sprite:
        return [Image.open(a.sprite).convert("RGBA")]
    im = Image.open(a.sheet).convert("RGBA")
    cols = max(1, im.width // a.frame_w)
    frames = []
    for i in range(a.frames):
        cx, cy = (i % cols) * a.frame_w, (i // cols) * a.frame_h
        frames.append(im.crop((cx, cy, cx + a.frame_w, cy + a.frame_h)))
    return frames


def load_row_frames(a):
    """Row-sheet mode: --rows-sheet IMG --x0 --cell --cols --row-map idle:0,working:6,..."""
    im = Image.open(a.rows_sheet).convert("RGBA")
    out = {}
    for part in a.row_map.split(","):
        st, r = part.split(":")
        r = int(r)
        frames = []
        for c in range(a.cols):
            x, y = a.x0 + c * a.cell, r * a.cell
            if y + a.cell > im.height or x + a.cell > im.width:
                break
            cell = im.crop((x, y, x + a.cell, y + a.cell))
            if cell.getbbox() is None:
                break
            frames.append(cell)
        if frames:
            out[st] = frames
    return out


def quantize_group(frames, grid, max_colors=20):
    small = [f.resize((grid, grid), Image.NEAREST) for f in frames]
    counts = Counter()
    for f in small:
        px = f.load()
        for y in range(grid):
            for x in range(grid):
                r, g, b, al = px[x, y]
                if al >= 128:
                    counts[(r, g, b)] += 1
    keep = [c for c, _ in counts.most_common(max_colors)]

    def nearest(c):
        best, bd = keep[0], 10**9
        for k in keep:
            d = sum((c[i] - k[i]) ** 2 for i in range(3))
            if d < bd:
                bd, best = d, k
        return best

    char_for = {c: CHARS[i] for i, c in enumerate(keep)}
    palette = {CHARS[i]: hex_of(c) for i, c in enumerate(keep)}
    grids = []
    for f in small:
        px = f.load()
        rows = []
        for y in range(grid):
            row = []
            for x in range(grid):
                r, g, b, al = px[x, y]
                if al < 128:
                    row.append(".")
                else:
                    c = (r, g, b)
                    if c not in char_for:
                        c = nearest(c)
                    row.append(char_for[c])
            rows.append("".join(row))
        grids.append(rows)
    return palette, grids


def hex_of(rgb):
    return "#%02x%02x%02x" % rgb


def rgb_of(h):
    h = h.lstrip("#")
    return tuple(int(h[i:i + 2], 16) for i in (0, 2, 4))


def quantize_frames(frames, grid, max_colors=18):
    small = [f.resize((grid, grid), Image.NEAREST) for f in frames]
    counts = Counter()
    for f in small:
        px = f.load()
        for y in range(grid):
            for x in range(grid):
                r, g, b, al = px[x, y]
                if al >= 128:
                    counts[(r, g, b)] += 1
    keep = [c for c, _ in counts.most_common(max_colors)]

    def nearest(c):
        best, bd = keep[0], 10**9
        for k in keep:
            d = sum((c[i] - k[i]) ** 2 for i in range(3))
            if d < bd:
                bd, best = d, k
        return best

    char_for = {c: CHARS[i] for i, c in enumerate(keep)}
    palette = {CHARS[i]: hex_of(c) for i, c in enumerate(keep)}
    out = []
    for f in small:
        px = f.load()
        rows = []
        for y in range(grid):
            row = []
            for x in range(grid):
                r, g, b, al = px[x, y]
                if al < 128:
                    row.append(".")
                else:
                    c = (r, g, b)
                    if c not in char_for:
                        c = nearest(c)
                    row.append(char_for[c])
            rows.append("".join(row))
        out.append(rows)
    return palette, out


def lum(h):
    r, g, b = [v / 255 for v in rgb_of(h)]
    return 0.2126 * r + 0.7152 * g + 0.0722 * b


def make_variants(palette, role_chars):
    out = {"default": {}}

    def transform(fn):
        d = {}
        for ch in role_chars:
            r, g, b = [v / 255 for v in rgb_of(palette[ch])]
            h, l, s = colorsys.rgb_to_hls(r, g, b)
            h, l, s = fn(h, l, s)
            rr, gg, bb = colorsys.hls_to_rgb(h % 1.0, max(0, min(1, l)), max(0, min(1, s)))
            d[ch] = hex_of((int(rr * 255), int(gg * 255), int(bb * 255)))
        return d

    out["void"] = transform(lambda h, l, s: (h + 0.55, l * 0.32, s * 0.35))
    out["cream"] = transform(lambda h, l, s: (h, l + (1 - l) * 0.55, s * 0.55))
    out["grey"] = transform(lambda h, l, s: (h, l, s * 0.08))
    out["golden"] = transform(lambda h, l, s: (0.09, min(1, l * 1.1 + 0.05), s * 1.15))
    out["rose"] = transform(lambda h, l, s: (0.95, l, s * 0.9))
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--sheet")
    ap.add_argument("--frame-w", type=int, default=72)
    ap.add_argument("--frame-h", type=int, default=72)
    ap.add_argument("--frames", type=int, default=1)
    ap.add_argument("--sprite")
    ap.add_argument("--rows-sheet")
    ap.add_argument("--x0", type=int, default=0)
    ap.add_argument("--cell", type=int, default=32)
    ap.add_argument("--cols", type=int, default=10)
    ap.add_argument("--row-map", default="")
    ap.add_argument("--grid", type=int, default=24)
    ap.add_argument("--scale", type=int, default=2)
    ap.add_argument("--frame-ms", type=int, default=125)
    ap.add_argument("--name", required=True)
    ap.add_argument("--label", default=None)
    ap.add_argument("--out", required=True)
    ap.add_argument("--no-variants", action="store_true")
    ap.add_argument("--max-colors", type=int, default=48)
    a = ap.parse_args()
    if a.rows_sheet:
        per_state = load_row_frames(a)
        all_frames = [f for st in per_state.values() for f in st]
        palette, grids = quantize_group(all_frames, a.grid, a.max_colors)
        frames_dict = {}
        pos = 0
        for st, st_frames in per_state.items():
            frames_dict[st] = grids[pos:pos + len(st_frames)]
            pos += len(st_frames)
        for s in ("idle", "working", "attention", "done"):
            frames_dict.setdefault(s, frames_dict.get("idle", [grids[0]]))
        grids = frames_dict["idle"]
    else:
        frames = load_frames(a)
        palette, grids = quantize_frames(frames, a.grid, a.max_colors)
        if len(grids) > 1:
            rotated = grids[1:] + grids[:1]
            frames_dict = {
                "idle": grids,
                "working": rotated,
                "attention": grids,
                "done": list(reversed(grids)),
            }
        else:
            frames_dict = {s: grids for s in ("idle", "working", "attention", "done")}
    role_chars = [ch for ch, hx in palette.items() if lum(hx) >= 0.18]
    pack = {
        "name": a.name,
        "label": a.label or a.name.capitalize(),
        "scale": a.scale,
        "frameMs": a.frame_ms,
        "palette": palette,
        "roles": {"fur": role_chars},
        "variants": {},
        "frames": frames_dict,
    }
    Path(a.out).write_text(json.dumps(pack, indent=1))
    print(f"wrote {a.out}: {len(palette)} colours, {len(grids)} frame(s) {a.grid}x{a.grid}, scale {a.scale}, variants {list(pack['variants'])}")


if __name__ == "__main__":
    main()
