# Pixel Grove — Specification

## 1. Purpose
A macOS menu bar app that shows the live state of every AI-agent terminal on a developer's Mac as cute pixel-art creatures in mini habitats, so you can tell at a glance which terminals are working, waiting for you, done, or idle — without switching windows.

Personal tool: each Mac tracks only its own terminals. No team/manager view, no server, no accounts.

## 2. Scope (current)
**In scope**
- Menu bar app (`LSUIElement`, no Dock icon) with custom pixel menu bar icon + app icon, using AppKit `NSStatusItem` + `NSPopover` (v0.2.4+; SwiftUI `MenuBarExtra` dropped because its icon could disappear after prolonged use).
- Popup: pixel-art world rendered in a `WKWebView` (Canvas 2D, no external dependencies). Canvas animation pauses when popup is closed and is throttled to 30fps while open.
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
- Click worker tile (or click a notification/toast) → jump to its terminal:
  - VS Code: resolve worker cwd to an exact **currently-open** workspace folder (`code --status` open folder names + `~/Library/Application Support/Code/User/workspaceStorage/*/workspace.json` exact path, walking cwd ancestors; requires unique basename match). Only then run `code --reuse-window <open-workspace-root>` so VS Code focuses that existing window. If no exact open workspace matches, only activate the owning VS Code process (`vscodePid` from process scan, else VS Code app). Never pass a subfolder/unopened cwd — v0.2.3 did that and VS Code replaced the active window's workspace, killing its terminals (the PMB-in-DRB-Hicom bug).
  - Terminal.app / iTerm2: AppleScript selects the tab/window with matching tty.
- Notifications: in-app toast (click → jump; X in the top right → close without jumping, v0.2.6+; auto-dismiss after 6s) with the terminal's animated animal icon, project name and detail. (System `UNUserNotificationCenter` is attempted but blocked for ad-hoc-signed apps; toast is the working path.)
- Built-in lightweight self-update from GitHub Releases (public repo `ridha-nm/grove-terminal-manager`): automatic check on launch, every 15 min while running, and when popup opens → popup pill `↑ UPDATE vX.Y AVAILABLE — CLICK TO INSTALL` → download `Grove.zip`, verify `SHA256.txt`, atomic app swap, reopen.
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
Grove.app (AppKit NSStatusItem + NSPopover + NSHostingController/WKWebView)  polls worker files every 0.5s
   │  pushes payload {workers, config, update} to scene.html only when changed
   │  (animal packs cached in memory and sent once per WebView load)
   ▼
scene.html (Canvas): backdrop + worker tiles + mini habitats + legend + update bar
   │  postMessage bridge: jump / setTheme / setAssign / setFavorites / finishSetup / quit / installUpdate
   ▼
Swift handlers: file writes to ~/.grove/config.json, AppleScript/CLI/NSRunningApplication jumps,
toast panel, updater (URLSession/curl/unzip/SHA-256, helper script)
```

### Files
- `app/GroveApp.swift` — app delegate/status item/popover, store, scanning, notifications, jump, updater.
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
- Process scan (`ps -axo pid,ppid,tty,command` every 10s): agent CLI on a tty → registers idle worker if none exists (project from `lsof` cwd; app + `vscodePid` from ancestor chain); enriches hook workers with `vscodePid`; dead pids pruned.
- Terminal.app window scan: every 10s, skipped when Terminal.app is not running; agent-keyword window names only, always idle (no fake working), removed when window closes.
- Precedence: hooks > process scan > Terminal window scan.

## 4. Update system
- Reports `CFBundleShortVersionString` vs latest GitHub release `tag_name` (semver compare).
- Check on launch, every 15 min while running (same timer as refresh), and when popup opens; throttled to once per 15 min via `~/.grove/last-update-check.txt` (`GROVE_CHECK_UPDATE_NOW=1` forces). Request uses `reloadIgnoringLocalCacheData`; in-flight guarded; skips once an update is already available.
- Install: download `Grove.zip` + `SHA256.txt` via `/usr/bin/curl`; verify SHA-256 (CryptoKit); unzip; spawn helper with sanitized env (`GROVE_*` removed); helper waits for Grove to exit, copies to `Grove.app.new`, validates `Contents/MacOS/Grove` + `Info.plist`, swaps via rename (`Grove.app` → `.old`, `.new` → `Grove.app`), removes old, clears quarantine, reopens; temp cleaned. `~/.grove` untouched.
- GitHub Actions on tags `v*`: build, zip `Grove.zip`, write `SHA256.txt`, attach both to GitHub Release.

## 5. Acceptance checks
- New CLI on a tty → idle worker appears; prompt/submit/tool/permission/stop transitions reflected in popup within ~1s.
- Disabled/closed terminals disappear; plain shell terminals never appear.
- Click tile → correct VS Code window (folder), Terminal.app tab, iTerm2 tab focused.
- Toast on attention and on Claude done: animated animal + project + detail; click → jump; X → close without jumping.
- Theme change alters backdrop only; animals unchanged.
- Update flow from release: pill appears; click installs, verifies hash, relaunches; no loop, no missing-bundle window.

### Verified 2026-12-24 (v0.2.6)
- Build `./build.sh` passed; version `0.2.6`, build `6`.
- Toast, simulated clicks in a test harness built from the app source: X closes with no jump; clicking the body or animal closes and jumps; no click closes at ~6s; long project names truncate clear of the X.
- Release workflow success; published `Grove.zip` matches `SHA256.txt`, contains v0.2.6, signature valid. The app in `/Applications` is identical to the published build and running.
- X clicked by hand on a real toast in the installed app: works (confirmed by the owner).

### Verified 2026-12-21 (v0.2.4/v0.2.5)
- Build `./build.sh` passed; version `0.2.5`, build `5`.
- Idle (popup closed): native CPU ~0.1–1.4% (was 12–20%). Popup open: native ~1–2% + WebContent ~10–15%. Popup closed after use: WebContent 0%.
- AppKit status item + popover: status item created; popover opened, rendered all workers, outside click closed it and paused WebKit.
- Jump fix tested via `GROVE_TEST_JUMP`: PMB deep subfolder (`DRB-Hicom Setup/Client data/Pos Malaysia Scope 1, 2, 3/Scope 1/PMB`) resolves to exact open root `/Users/ridhamohamed/Downloads/DRB-Hicom Setup`; jumped with 4 VS Code workspaces unchanged and all Claude PIDs unchanged. `ttys004` jump focused IOI Question Refinements window with workspaces/PIDs unchanged.
- Update check: temp v0.2.3 build found live v0.2.4, showed `↑ UPDATE v0.2.4 AVAILABLE — CLICK TO INSTALL` (also via backdated 15-min stamp path); clicking pill downloaded, verified SHA-256, swapped bundle to v0.2.4 and relaunched.
- Not tested: real 15-min wall-clock wait (tested via backdated stamp); actual system-notification click on another Mac (same `jump(id:)` path tested via `GROVE_TEST_JUMP` / toast code); iTerm2 (not installed).
- Menu bar note: macOS hides overflowing menu-bar icons in the chevron; Grove's `NSStatusItem` can appear there when many items are present.

### Verified 2026-12-19
- VS Code jump: `ttys002` → Terminal Manager window focused/frontmost; `ttys011` → Agentic v3 Dashboard Testing window focused/frontmost.
- Terminal.app jump: `ttys000` → Terminal frontmost, window 1 selected tab tty = `/dev/ttys000`.
- iTerm2 jump: not tested (iTerm2 not installed on this Mac; AppleScript path mirrors Terminal.app).
- Needs-you toast (`PermissionRequest`): toast shows animated animal, `GROVE · NEEDS YOU`, project + detail; click jumps to VS Code and closes; auto-dismiss after ~6s.
- Claude-finished toast (`Stop` from `working`): toast shows animated animal, `GROVE · CLAUDE FINISHED`, project + detail; click jumps and closes.
