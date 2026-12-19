# Changelog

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
