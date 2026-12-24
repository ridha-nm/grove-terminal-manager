# Changelog

## v0.2.6 — 2026-12-24
- Toast close button (top right): dismisses the toast without jumping to the terminal. Clicking elsewhere still jumps; auto-dismiss stays at 6s.
- Verified with simulated clicks on the toast code: close, jump, and timeout.

## v0.2.5 — 2026-12-21
- Automatic update checks: every 15 minutes while running, on launch, and when the popup opens; GitHub API request uses `reloadIgnoringLocalCacheData`; stops polling once an update is available.
- Verified pill appears and click-to-install swaps + relaunches the app end to end against the live v0.2.4 release.
- Updated README, SPEC, RESUME and prompt docs for v0.2.4/v0.2.5 behavior.

## v0.2.4 — 2026-12-21
- Replaced SwiftUI `MenuBarExtra` with AppKit `NSStatusItem` + `NSPopover` so the menu bar icon does not disappear after prolonged use.
- Fixed notification / tile jump closing the VS Code terminal: `code --reuse-window` now only receives an exact, currently-open workspace folder; otherwise it only activates VS Code.
- Performance: cached animal data and sent it once per WebView, push UI only on change, pause canvas when popup closed and throttle to 30fps while open, scans every 10s and skip Terminal scan when Terminal is not running, avoid republishing unchanged workers.
- Verified idle CPU ~0.1–1.4%, popup-open native ~1–2% + WebContent ~10–15%, popup-closed WebContent 0%, jump test leaves all VS Code workspaces and Claude PIDs unchanged, popover renders and closes cleanly.

## v0.2.3 — 2026-12-19
- Added **mini-reid** (41st animal): 4 states × 4 frames from a 4×4 Gemini action sheet, with its own space mini-habitat (starfield, ringed planet, lunar ground).
- Fixed sprites floating above the ground: each state anchors its lowest drawn pixel to the tile ground line (handles 64×64 transparent bottom padding; jump frames keep relative lift).
- Removed ground shadow for underwater animals (mermaid, otter, bubbleshell).
- Added README screenshots (`docs/screenshots/`: garden, space, ocean) and `PROMPT-NEW-CHARACTER.md` (Gemini prompt for a new 4×4 = 16-frame character from a description or reference image).
- Updated README, SPEC, RESUME, CHANGELOG and RELEASE_NOTES for 41 animals + space habitat.
- Verified jump + toast flows: VS Code folder-window jumps, Terminal.app tab jump, needs-you + Claude-finished toasts and click-to-jump. (iTerm2 not installed — untested.)

## v0.2.2 — 2026-12-19
- Fixed update loop / Dock pulsing: removed test-only env hooks (`GROVE_FAKE_CURRENT_VERSION`, `GROVE_TEST_INSTALL_UPDATE`) that could leak through relaunch and re-trigger updates every ~3s.
- Update helper now launches with sanitized environment (all `GROVE_*` vars stripped) so nothing leaks into the relaunched app.

## v0.2.1 — 2026-12-19
- Atomic app swap in self-update helper: copies to `Grove.app.new`, validates executable + Info.plist, then swaps via rename — no window where the app bundle is missing/broken.
- Installer self-contained inside app bundle (`Contents/Resources/install.sh` + `bin/`).

## v0.2.0 — 2026-12-19
- Added lightweight self-update from GitHub Releases: daily check, popup pill `↑ UPDATE vX.Y AVAILABLE — CLICK TO INSTALL`, download `Grove.zip`, verify `SHA256.txt`, swap app, reopen.
- Release workflow now publishes `Grove.zip` + `SHA256.txt` on `v*` tags.

## v0.1.0 — 2026-12-19
Initial public release.
- macOS menu bar app (SwiftUI MenuBarExtra + WKWebView scene), custom pixel app icon + menu bar template icon.
- 40 built-in animals (4 states × 4-frame animations), 5 backgrounds/themes, per-tile mini habitats (ocean, cozy, tree, bamboo, ice, lab, wild meadow).
- Agent-only tracking: Claude Code hooks + process scan for Claude Flash / Codex / Gemini / Aider / OpenCode / Cursor / Goose / Cline; Terminal.app window scan for pre-hook sessions.
- Click worker → jump to VS Code / Terminal.app / iTerm2 (exact VS Code folder window via CLI + owning process activation).
- Toast notifications with animated animal icon, project name, jump on click.
- Generic top-3 favourite animals rotate across terminals (stable order); per-terminal pencil (✎) animal picker; SETTINGS for background + top-3; first-run wizard; locked original artwork colours (colour customisation disabled for now).
- Layout: centered fixed header, sticky bottom legend (counts + hint), no empty scroll gap; capybara idle stray-fruit frame fixed.
- Installer (`install.sh`), updater script (`update.sh`), GitHub Actions release workflow, README, MIT license.
