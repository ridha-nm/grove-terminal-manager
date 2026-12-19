# Pixel Grove — Specification

## 1. Purpose
A macOS menu bar app that shows the live state of every AI-agent terminal on a developer's Mac as cute pixel-art creatures in mini habitats, so you can tell at a glance which terminals are working, waiting for you, done, or idle — without switching windows.

Personal tool: each Mac tracks only its own terminals. No team/manager view, no server, no accounts.

## 2. Scope (current)
**In scope**
- Menu bar app (`LSUIElement`, no Dock icon) with custom pixel menu bar icon + app icon.
- Popup: pixel-art world rendered in a `WKWebView` (Canvas 2D, no external dependencies).
- Track **agent terminals only**: Claude Code (precise events via Claude Code hooks) + Claude Flash / Codex / Gemini / Aider / OpenCode / Cursor / Goose / Cline agents detected by process scan. Plain shells are ignored.
- 41 built-in animals, each with 4 states × 4 animation frames (64×64 grid, scale 1): `idle`, `working`, `attention` ("needs you"), `done`.
- Sprites ground automatically: each state anchors its lowest drawn pixel to the tile ground line (64×64 frames may have transparent bottom padding; jump frames keep their relative lift). Underwater animals (ocean habitat) draw no ground shadow.
- Per-tile mini habitats (inside each worker tile; app background untouched):
  - Ocean: mermaid, otter, bubbleshell
  - Cozy: cat, dog, kitten, puppy, hamster, guinea pig, mouse, rat, ferret, goldfish
  - Tree: parrot, budgie, koala
  - Bamboo grove: panda
  - Icy area: penguin
  - Lab: robot
  - Space: mini-reid (starfield, ringed planet, lunar ground)
  - Wild meadow: all other animals
- 5 app backgrounds/themes: `garden` (default), `ocean`, `cozy`, `wild` (MEADOW), `space` — chosen in SETTINGS or THEME button.
- Animal selection per terminal: manual pencil assignment > rotation through generic top-3 favourites (stable order: project then tty id) > sprout critter. Empty state shows favourite #1. Theme changes never change animals.
- Click worker tile → jump to its terminal:
  - VS Code: `code --reuse-window <cwd>` + activate owning VS Code process pid (`vscodePid` captured by process scan).
  - Terminal.app / iTerm2: AppleScript selects the tab/window with matching tty.
- Notifications: in-app toast (click → jump) with the terminal's animated animal icon, project name and detail. (System `UNUserNotificationCenter` is attempted but blocked for ad-hoc-signed apps; toast is the working path.)
- Built-in lightweight self-update from GitHub Releases (public repo `ridha-nm/grove-terminal-manager`): daily check → popup pill `↑ UPDATE vX.Y AVAILABLE — CLICK TO INSTALL` → download `Grove.zip`, verify `SHA256.txt`, atomic app swap, reopen.
- First-run wizard (background + top-3 animals) once; SETTINGS reopens anytime; per-terminal pencil (✎) edits animal only.

**Out of scope (for now)**
- Colour customisation of animals (roles/palettes exist in pack data + tooling but UI disabled; animals use original artwork colours).
- Sparkle 2 auto-update (needs Apple Developer ID signing/notarization).
- Team/cloud visibility, Windows/Linux, non-Claude hook bridges beyond process scan.

## 3. Architecture
```
Claude Code hooks (/hooks/claude-hook.sh) ─┐
Process scan (ps / lsof / ancestors) ──────┤→ ~/.grove/workers/<tty>.json
Terminal.app window scan (osascript) ──────┘        │
                                                   ▼
Grove.app (SwiftUI MenuBarExtra + WKWebView)  polls every 0.5s
   │  sends payload {workers, config, animals, update} to scene.html
   ▼
scene.html (Canvas): backdrop + worker tiles + mini habitats + legend + update bar
   │  postMessage bridge: jump / setTheme / setAssign / setFavorites / finishSetup / quit / installUpdate
   ▼
Swift handlers: file writes to ~/.grove/config.json, AppleScript/CLI/NSRunningApplication jumps,
toast panel, updater (URLSession/curl/unzip/SHA-256, helper script)
```

### Files
- `app/GroveApp.swift` — app, store, scanning, notifications, jump, updater.
- `app/scene.html` — renderer + UI overlays (setup/settings, legend, tooltip, update bar, update pill CSS).
- `app/animals/*.json` — 41 packs: `name,label,scale,frameMs,palette,roles,palettes,frames{idle,working,attention,done}` (4 frames each, 64×64).
- `app/backgrounds/{garden,ocean,cozy,wild,space}.png` — 400×560.
- `app/icons/` — `AppIcon.icns`, `AppIcon.iconset`, `menubar.png` (18×18 template).
- `bin/grove-status` — python3 CLI writing worker state files (`hook <event>`, `list`, etc.).
- `hooks/claude-hook.sh` — Claude hook bridge (`$1` event, JSON stdin: SessionStart, UserPromptSubmit, PreToolUse, PostToolUse, PermissionRequest, Notification, Stop, SessionEnd).
- `docs/screenshots/` — README screenshots (garden, space, ocean).
- `PROMPT-NEW-CHARACTER.md` — Gemini prompt for generating a new 4×4 animal sheet.
- `bin/grove-actions2pack.py` — convert 4×4 / 2×2 action sheets into animal packs.
- `build.sh`, `install.sh`, `update.sh`, `.github/workflows/release.yml`.

### State model
`~/.grove/workers/<id>.json` (id = tty e.g. `ttys005`):
`id, kind (claude|agent), state (working|attention|done|idle), project, title, cwd, tty, app (vscode|terminal|iterm), since, started, exited, pid, session?, vscodePid?`

`~/.grove/config.json`: `theme`, `favorites [up to 3]`, `assign {project: animal}`, `setupDone`.
Config writes are done by Swift (`saveConfig`) on messages from the web view.

### Detection rules
- Claude hooks own state for ttys they track (working/attention/done/idle + project/title).
- Process scan (`ps -axo pid,ppid,tty,command` every 2.5s): agent CLI on a tty → registers idle worker if none exists (project from `lsof` cwd; app + `vscodePid` from ancestor chain); enriches hook workers with `vscodePid`; dead pids pruned.
- Terminal.app window scan: agent-keyword window names only, always idle (no fake working), removed when window closes.
- Precedence: hooks > process scan > Terminal window scan.

## 4. Update system
- Reports `CFBundleShortVersionString` vs latest GitHub release `tag_name` (semver compare).
- Check at launch if >20h since `~/.grove/last-update-check.txt` (`GROVE_CHECK_UPDATE_NOW=1` forces).
- Install: download `Grove.zip` + `SHA256.txt` via `/usr/bin/curl`; verify SHA-256 (CryptoKit); unzip; spawn helper with sanitized env (`GROVE_*` removed); helper waits for Grove to exit, copies to `Grove.app.new`, validates `Contents/MacOS/Grove` + `Info.plist`, swaps via rename (`Grove.app` → `.old`, `.new` → `Grove.app`), removes old, clears quarantine, reopens; temp cleaned. `~/.grove` untouched.
- GitHub Actions on tags `v*`: build, zip `Grove.zip`, write `SHA256.txt`, attach both to GitHub Release.

## 5. Acceptance checks
- New CLI on a tty → idle worker appears; prompt/submit/tool/permission/stop transitions reflected in popup within ~1s.
- Disabled/closed terminals disappear; plain shell terminals never appear.
- Click tile → correct VS Code window (folder), Terminal.app tab, iTerm2 tab focused.
- Toast on attention and on Claude done: animated animal + project + detail; click → jump.
- Theme change alters backdrop only; animals unchanged.
- Update flow from release: pill appears; click installs, verifies hash, relaunches; no loop, no missing-bundle window.

### Verified 2026-12-19
- VS Code jump: `ttys002` → Terminal Manager window focused/frontmost; `ttys011` → Agentic v3 Dashboard Testing window focused/frontmost.
- Terminal.app jump: `ttys000` → Terminal frontmost, window 1 selected tab tty = `/dev/ttys000`.
- iTerm2 jump: not tested (iTerm2 not installed on this Mac; AppleScript path mirrors Terminal.app).
- Needs-you toast (`PermissionRequest`): toast shows animated animal, `GROVE · NEEDS YOU`, project + detail; click jumps to VS Code and closes; auto-dismiss after ~6s.
- Claude-finished toast (`Stop` from `working`): toast shows animated animal, `GROVE · CLAUDE FINISHED`, project + detail; click jumps and closes.
