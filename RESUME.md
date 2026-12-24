# Resume / handoff — Pixel Grove

**Repo:** https://github.com/ridha-nm/grove-terminal-manager (public, MIT)
**Local:** `/Users/ridhamohamed/Terminal Manager` (branch `main`, tracks origin)
**Latest release:** `v0.2.6` (assets: `Grove.zip`, `SHA256.txt`), app installed at `/Applications/Grove.app` (v0.2.6, 2026-12-24).

## Current state (all done, deployed, released)
- Agent terminals tracked: Claude Code hooks + process scan (VS Code / Terminal / iTerm agent CLIs); plain shells ignored.
- 41 animals (incl. mini-reid + space habitat), mini habitats, 5 backgrounds, top-3 rotation + per-terminal pencil, toasts with animal, jump, lightweight auto-update, atomic swap, clean header/legend layout.
- Sprite grounding fixed: each state anchors its lowest drawn pixel to the tile ground line; ocean animals (mermaid, otter, bubbleshell) have no ground shadow.
- **v0.2.4**:
  - Replaced SwiftUI `MenuBarExtra` with AppKit `NSStatusItem` + `NSPopover` (menu bar icon could disappear after prolonged use).
  - Fixed notification/tile jump killing VS Code terminals: only runs `code --reuse-window <exact currently-open workspace root>` after verifying via `code --status` + workspaceStorage; otherwise only activates VS Code (never opens/switches workspace). PMB deep subfolder now resolves to DRB-Hicom Setup root.
  - Perf: animal data cached/sent once per WebView, UI pushed only on change, canvas paused when popup closed + throttled 30fps while open, scans every 10s, Terminal scan skipped when Terminal not running, unchanged workers not republished. Idle CPU ~0.1–1.4% (was 12–20%).
- **v0.2.5**: automatic update checks on launch, every 15 min while running, and on popup open; 15-min stamp throttle; `reloadIgnoringLocalCacheData`; stops polling once update is available.
- **v0.2.6**: X button in the toast's top right (`ToastCloseButton`) closes it without jumping; clicking elsewhere still jumps, auto-dismiss still 6s.
- README has screenshots (`docs/screenshots/garden.png`, `space.png`, `ocean.png`); `PROMPT-NEW-CHARACTER.md` added for generating new 4×4 (16-frame) animals from a description or image. Custom `~/.grove/animals/*.json` packs load on Grove restart (cached at app start).
- README, SPEC.md, CHANGELOG.md, RELEASE_NOTES.md and RESUME.md updated through v0.2.6. PROMPT files are not affected by v0.2.6.

## Verified
- **2026-12-24** (v0.2.6): toast X, body click and 6s timeout tested with simulated clicks; release workflow success; checksum matches; installed app identical to the published build. X also clicked by hand on a real toast: works.
- **2026-12-21**: `./build.sh` passed; versions `0.2.4`/`0.2.5`; release workflow success for both; assets `Grove.zip` + `SHA256.txt` on GitHub.
- CPU: idle ~0.1–1.4%; popup open native ~1–2% + WebContent ~10–15%; popup closed WebContent 0%.
- AppKit status item + popover: opened/rendered/closed cleanly; outside click pauses WebKit.
- Jump: `GROVE_TEST_JUMP=ttys004` focused IOI window; PMB deep-subfolder test resolved to DRB-Hicom Setup root; all VS Code workspaces and Claude PIDs unchanged.
- Update: temp v0.2.3 build showed `↑ UPDATE v0.2.4 AVAILABLE` (incl. 15-min stamp path); click downloaded, SHA-256 verified, swapped bundle and relaunched.
- **2026-12-19**: VS Code folder-window jump (`ttys002` Terminal Manager, `ttys011` Agentic v3 Dashboard Testing), Terminal.app tab jump (`ttys000` selected tab `/dev/ttys000`); needs-you toast (PermissionRequest) and Claude-finished toast (Stop) both show animated animal + project + detail, click → jump + dismiss, auto-dismiss ~6s.
- Not tested: iTerm2 (not installed); real 15-min wall-clock wait (tested via backdated stamp); actual system-notification click on another Mac (same `jump(id:)` path tested).
- Note: toast panel sits at statusBar level and is partly covered while popup is open (popup is higher level).
- Note: macOS menu bar overflow can hide Grove's status icon under the chevron when many menu bar items exist; icon is still present.

## Quick commands
```sh
./update.sh                       # git pull + rebuild + reinstall + restart
./build.sh                        # build dist/Grove.app
./install.sh                      # install CLI + Claude hooks + app, restart
git tag vX.Y.Z && git push origin vX.Y.Z   # triggers Actions → release Grove.zip + SHA256.txt + notes from RELEASE_NOTES.md
gh run watch                      # watch release build
```
Dev: `GROVE_DEV_WINDOW=1 ./dist/Grove.app/Contents/MacOS/Grove` opens popup UI in a window;
`GROVE_DEV_WINDOW=1 GROVE_TEST_JUMP=<tty> ./dist/Grove.app/Contents/MacOS/Grove` fires click-to-jump on launch (needs the dev window so the webview loads); `GROVE_CHECK_UPDATE_NOW=1` forces update check.
(Never export GROVE_* vars around `open /Applications/Grove.app` — they can leak into relaunches.)

## Key files
- `app/GroveApp.swift` — app delegate/status item/popover, store, scanning, notifications, jump, updater
- `app/scene.html` — renderer, habitats, setup/settings, legend, update pill (30fps active loop)
- `app/animals/*.json` (41 packs), `app/backgrounds/*.png`, `app/icons/`
- `docs/screenshots/` — README screenshots
- `bin/grove-status`, `bin/grove-actions2pack.py`, `hooks/claude-hook.sh`
- `PROMPT-NEW-CHARACTER.md` — new character prompt (4×4 = 16 frames)
- `.github/workflows/release.yml`

## Known limits / next ideas
- Colours customisation disabled (roles/palettes data + tooling still in repo: `bin/grove-actions2pack.py`, `grove-palette-check.py`, etc. — gitignored outputs, some scripts untracked?).
- Ad-hoc signed: Gatekeeper/notifications require right-click open / installer xattr; Apple Developer ID would enable real system notifications + Sparkle 2 auto-update.
- VS Code jump focuses the window only when cwd maps to an exact currently-open workspace folder; otherwise it activates VS Code's last active window (safe fallback; never opens/switches workspace). Exact terminal tab inside VS Code not selected (would need Accessibility API or a VS Code extension).
- Terminal.app jump uses tty matching; iTerm2 script mirrors it (not tested here — iTerm not installed).
- Sparkle: integrate once Developer ID exists (see SPEC/README update section).
- Tracking: only agent terminals by design; if a new agent CLI appears add keyword in Swift `syncAgentProcesses` + `applyTerminalScan`.
- Older clients on v0.2.3/v0.2.4 still use their old 20h update stamp until they update once.

## Gotchas
- `~/.grove/config.json` is per-user; keep `setupDone`, `theme`, `favorites`, `assign`.
- Release workflow builds on `macos-latest` (arm64) — Apple Silicon only.
- GitHub repo `Pantas-bd/grove-terminal-manager` was deleted; only `ridha-nm` exists.
- `.env` / SpriteCook key is gitignored, not needed by the app.
- Update check stamp: `~/.grove/last-update-check.txt` (15-min TTL in v0.2.5+).
