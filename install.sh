#!/bin/zsh
# Install Grove for the current user.
# Works from the repo (./install.sh) or from inside Grove.app/Contents/Resources/install.sh
set -euo pipefail
DIR="${0:A:h}"

if [[ -x "$DIR/bin/grove-status" && -f "$DIR/hooks/claude-hook.sh" ]]; then
  # running from the repo
  BIN_SRC="$DIR/bin"
  HOOK_SRC="$DIR/hooks/claude-hook.sh"
  if [[ -x "$DIR/build.sh" ]]; then "$DIR/build.sh"; fi
  APP_SRC="$DIR/dist/Grove.app"
else
  # running from inside the app bundle: Grove.app/Contents/Resources/bin
  BIN_SRC="$DIR/bin"
  HOOK_SRC="$DIR/bin/claude-hook.sh"
  APP_SRC="${DIR}/../.."
fi

PREFIX="$HOME/.grove"
mkdir -p "$PREFIX/bin"
cp "$BIN_SRC/grove-status" "$PREFIX/bin/grove-status" && chmod +x "$PREFIX/bin/grove-status"
cp "$HOOK_SRC" "$PREFIX/bin/claude-hook.sh" && chmod +x "$PREFIX/bin/claude-hook.sh"

DEST="/Applications/Grove.app"
if [[ ! -w /Applications ]]; then
  mkdir -p "$HOME/Applications"
  DEST="$HOME/Applications/Grove.app"
fi
if [[ "${APP_SRC:A}" != "${DEST:A}" ]]; then
  rm -rf "$DEST"
  cp -R "$APP_SRC" "$DEST"
fi
xattr -dr com.apple.quarantine "$DEST" 2>/dev/null || true

python3 - <<'PY'
import json, os, shutil
p = os.path.expanduser("~/.claude/settings.json")
hook = os.path.expanduser("~/.grove/bin/claude-hook.sh")
events = ["SessionStart", "UserPromptSubmit", "PreToolUse", "PostToolUse",
          "PermissionRequest", "Notification", "Stop", "SessionEnd"]
d = json.load(open(p)) if os.path.exists(p) else {}
hooks = d.setdefault("hooks", {})
changed = False
for ev in events:
    arr = hooks.setdefault(ev, [])
    exists = any("claude-hook.sh" in h.get("command", "")
                 for g in arr for h in g.get("hooks", []))
    if not exists:
        arr.append({"matcher": "", "hooks": [{"type": "command", "command": f'"{hook}" {ev}', "timeout": 5}]})
        changed = True
if changed:
    if os.path.exists(p):
        shutil.copy(p, p + ".bak-grove")
    json.dump(d, open(p, "w"), indent=2)
    print("Claude hooks installed (backup: settings.json.bak-grove)")
else:
    print("Claude hooks already present")
PY

pkill -f "Grove.app/Contents/MacOS/Grove" 2>/dev/null || true
sleep 0.4
open "$DEST"
echo "Installed. App: $DEST"
echo "Open a NEW terminal to pick up tracking."
