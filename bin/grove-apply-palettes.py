#!/usr/bin/env python3
"""grove-apply-palettes — apply Gemini's per-animal colour suggestions to the packs, drop the 'accent' role,
and keep only colours that pass the feature-contrast rule (eyes / nose / mouth / outline stay readable).

Usage: python3 bin/grove-apply-palettes.py /tmp/gemini-palettes.json
"""
import colorsys
import json
import shutil
import sys
from pathlib import Path

HOME_DIR = Path.home() / ".grove" / "animals"
BACKUP_DIR = Path.home() / ".grove" / "animals-backup"
USER_DIR = Path(__file__).resolve().parent.parent / "user-packs" / "gemini-actions"
REPO = Path(__file__).resolve().parent.parent
FEATURE_MIN_DIFF = 0.05
DROP_ROLES = {"accent"}


def hex_to_hsl(hex_in):
    hx = hex_in.lstrip("#")
    if len(hx) == 3:
        hx = "".join(c + c for c in hx)
    r, g, b = [int(hx[i:i + 2], 16) / 255 for i in (0, 2, 4)]
    mx, mn = max(r, g, b), min(r, g, b)
    h = s = 0.0
    l = (mx + mn) / 2
    if mx != mn:
        d = mx - mn
        s = d / (2 - mx - mn) if l > 0.5 else d / (mx + mn)
        if mx == r:
            h = ((g - b) / d + (6 if g < b else 0)) / 6
        elif mx == g:
            h = ((b - r) / d + 2) / 6
        else:
            h = ((r - g) / d + 4) / 6
    return h, l, s


def hsl_to_hex(h, s, l):
    h %= 1.0
    def hue2rgb(p, q, t):
        if t < 0: t += 1
        if t > 1: t -= 1
        if t < 1 / 6: return p + (q - p) * 6 * t
        if t < 1 / 2: return q
        if t < 2 / 3: return p + (q - p) * (2 / 3 - t) * 6
        return p
    if s == 0:
        r = g = b = l
    else:
        q = l * (1 + s) if l < 0.5 else l + s - l * s
        p2 = 2 * l - q
        r = hue2rgb(p2, q, h + 1 / 3); g = hue2rgb(p2, q, h); b = hue2rgb(p2, q, h - 1 / 3)
    return "#%02x%02x%02x" % (round(r * 255), round(g * 255), round(b * 255))


def rel_lum(hex_in):
    hx = hex_in.lstrip("#")
    if len(hx) == 3:
        hx = "".join(c + c for c in hx)
    vals = []
    for i in (0, 2, 4):
        v = int(hx[i:i + 2], 16) / 255
        vals.append(v / 12.92 if v <= 0.03928 else ((v + 0.055) / 1.055) ** 2.4)
    return 0.2126 * vals[0] + 0.7152 * vals[1] + 0.0722 * vals[2]


def apply_role_color(palette, chars, color):
    t = hex_to_hsl(color)
    orig = [(ch, hex_to_hsl(palette[ch])) for ch in chars if ch in palette]
    if not orig:
        return
    avg_l = sum(o[1][1] for o in orig) / len(orig)
    for ch, o in orig:
        rel = (o[1] - avg_l) / avg_l if avg_l > 0.02 else 0
        l = max(0.07, min(0.96, t[1] + rel * 0.42))
        palette[ch] = hsl_to_hex(t[0], max(0.05, t[2]), l)


def guard_features(pal, roles):
    role_chars = {c for v in roles.values() for c in v}
    feat = [rel_lum(v) for k, v in pal.items() if k not in role_chars]
    if not feat:
        return
    lo_f, hi_f = min(feat), max(feat)
    def dist(lum):
        return min(abs(lum - f) for f in feat)
    for chars in roles.values():
        for ch in chars:
            if ch not in pal:
                continue
            hx = pal[ch]
            if dist(rel_lum(hx)) >= FEATURE_MIN_DIFF:
                continue
            h, l, sq = hex_to_hsl(hx)
            best_hex, best_score = hx, dist(rel_lum(hx))
            for target in (hi_f + 0.06, lo_f - 0.06):
                if not (0.005 < target <= 0.95):
                    continue
                lo, hi = 0.02, 0.99
                for _ in range(18):
                    mid = (lo + hi) / 2
                    if rel_lum(hsl_to_hex(h, sq, mid)) < target:
                        lo = mid
                    else:
                        hi = mid
                cand = hsl_to_hex(h, sq, (lo + hi) / 2)
                sc = dist(rel_lum(cand))
                if sc > best_score:
                    best_score, best_hex = sc, cand
                if sc >= FEATURE_MIN_DIFF:
                    best_hex = cand
                    break
            pal[ch] = best_hex


def failing_count(pal, roles, chars):
    role_chars = {c for v in roles.values() for c in v}
    feat = [rel_lum(v) for k, v in pal.items() if k not in role_chars]
    if not feat:
        return 0
    n = 0
    for ch in chars:
        lum = rel_lum(pal[ch])
        if min(abs(lum - f) for f in feat) < FEATURE_MIN_DIFF:
            n += 1
    return n


def role_color_allowed(pack, role, color):
    chars = pack["roles"].get(role) or []
    if not chars:
        return True
    orig = dict(pack["palette"])
    base_fail = failing_count(orig, pack["roles"], chars)
    pal = dict(pack["palette"])
    apply_role_color(pal, chars, color)
    guard_features(pal, pack["roles"])
    new_fail = failing_count(pal, pack["roles"], chars)
    return new_fail == 0 or new_fail <= base_fail


def main():
    if len(sys.argv) < 2:
        raise SystemExit("usage: grove-apply-palettes.py <gemini-palettes.json>")
    suggestions = json.loads(Path(sys.argv[1]).read_text())
    # keep a copy in the repo
    (REPO / "palette-suggestions.json").write_text(json.dumps(suggestions, indent=1))
    BACKUP_DIR.mkdir(parents=True, exist_ok=True)
    report = []
    for f in sorted(HOME_DIR.glob("*.json")):
        p = json.loads(f.read_text())
        name = p.get("name")
        changed = False
        for r in list(DROP_ROLES):
            if r in p.get("roles", {}):
                del p["roles"][r]
                changed = True
        sugg = suggestions.get(name, {})
        palettes = {}
        for role in p.get("roles", {}):
            raw = sugg.get(role, [])
            allowed = []
            for c in raw:
                c = c.lower()
                if c not in allowed and role_color_allowed(p, role, c):
                    allowed.append(c)
            if allowed:
                palettes[role] = allowed[:8]
        if palettes:
            p["palettes"] = palettes
            changed = True
        elif "palettes" in p:
            del p["palettes"]
            changed = True
        if changed:
            shutil.copy(f, BACKUP_DIR / f.name)
            text = json.dumps(p, indent=1)
            f.write_text(text)
            uf = USER_DIR / f.name
            if uf.parent.exists():
                uf.write_text(text)
            report.append((name, {r: len(v) for r, v in palettes.items()}))
    for name, pal in report:
        print(f"{name}: palettes {pal}")
    print(f"updated {len(report)} packs")


if __name__ == "__main__":
    main()
