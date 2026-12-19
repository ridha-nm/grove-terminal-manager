#!/usr/bin/env python3
"""grove-apply-parts — apply an exported animal-parts.json (from parts-picker.html) to the installed packs.

For every animal: only the listed roles stay recolourable; all other roles are removed (their colours
become fixed along with outline / eyes / nose / mouth / highlights / props).
Usage: python3 bin/grove-apply-parts.py ~/Downloads/animal-parts.json
"""
import json
import os
import shutil
import sys
from pathlib import Path

HOME_DIR = Path.home() / ".grove" / "animals"
BACKUP_DIR = Path.home() / ".grove" / "animals-backup"
USER_DIR = Path(__file__).resolve().parent.parent / "user-packs" / "gemini-actions"


def main():
    if len(sys.argv) < 2:
        raise SystemExit("usage: grove-apply-parts.py <animal-parts.json>")
    choices = json.loads(Path(sys.argv[1]).read_text())
    BACKUP_DIR.mkdir(parents=True, exist_ok=True)
    applied = []
    for name, allowed in choices.items():
        f = HOME_DIR / f"{name}.json"
        if not f.exists():
            print("skip (no pack):", name)
            continue
        shutil.copy(f, BACKUP_DIR / f.name)  # backup before edit
        p = json.loads(f.read_text())
        roles = p.get("roles", {})
        allowed_set = set(allowed if isinstance(allowed, list) else [])
        new_roles = {r: roles[r] for r in roles if r in allowed_set}
        p["roles"] = new_roles
        text = json.dumps(p, indent=1)
        f.write_text(text)
        uf = USER_DIR / f.name
        if uf.parent.exists():
            uf.write_text(text)
        applied.append((name, sorted(roles.keys()), sorted(new_roles.keys())))
    for name, before, after in applied:
        print(f"{name}: {before} -> {after}")
    print(f"applied to {len(applied)} packs (backup in {BACKUP_DIR})")


if __name__ == "__main__":
    main()
