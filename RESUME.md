# Resume / handoff — Pixel Grove

**Repo:** https://github.com/ridha-nm/grove-terminal-manager (public, MIT)
**Local:** `/Users/ridhamohamed/Terminal Manager` (branch `main`, tracks origin)
**Latest release:** `v0.2.4` (assets: `Grove.zip`, `SHA256.txt`), app installed at `/Applications/Grove.app`.

## Current state (all done, deployed, released)
- Agent terminals tracked: Claude Code hooks + process scan (VS Code / Terminal / iTerm agent CLIs); plain shells ignored.
- 41 animals (incl. mini-reid + space habitat), mini habitats, 5 backgrounds, top-3 rotation + per-terminal pencil, toasts with animal, jump (VS Code exact folder window), lightweight auto-update, atomic swap, clean header/legend layout.
- Sprite grounding fixed: each state anchors its lowest drawn pixel to the tile ground line; ocean animals (mermaid, otter, bubbleshell) have no ground shadow.
- README has screenshots (`docs/screenshots/garden.png`, `space.png`, `ocean.png`); `PROMPT-NEW-CHARACTER.md` added for generating new 4×4 (16-frame) animals from a description or image.
- README, SPEC.md, CHANGELOG.md, RELEASE_NOTES.md, RESUME.md updated.
- Update loop fixed in v0.2.2 (no test env hooks; helper env sanitized).
- **Verified 2026-12-19**: VS Code folder-window jump (`ttys002` Terminal Manager, `ttys011` Agentic v3 Dashboard Testing), Terminal.app tab jump (`ttys000` selected tab `/dev/ttys000`); needs-you toast (PermissionRequest) and Claude-finished toast (Stop) both show animated animal + project + detail, click → jump + dismiss, auto-dismiss ~6s. iTerm2 not installed — untested.
- Note: toast panel sits at statusBar level and is partly covered while the popup is open (popup is higher level).

## Quick commands
```sh
./update.sh                       # git pull + rebuild + reinstall + restart
./build.sh                        # build dist/Grove.app
./install.sh                      # install CLI + Claude hooks + app, restart
git tag v0.3.0 && git push origin v0.3.0   # triggers Actions → release Grove.zip + SHA256.txt + notes from RELEASE_NOTES.md
gh run watch                      # watch release build
```
Dev: `GROVE_DEV_WINDOW=1 ./dist/Grove.app/Contents/MacOS/Grove` opens popup UI in a window;
`GROVE_DEV_WINDOW=1 GROVE_TEST_JUMP=<tty> ./dist/Grove.app/Contents/MacOS/Grove` fires click-to-jump on launch (needs the dev window so the webview loads); `GROVE_CHECK_UPDATE_NOW=1` forces update check.
(Never export GROVE_* vars around `open /Applications/Grove.app` — they can leak into relaunches.)

## Key files
- `app/GroveApp.swift` — app/store/scanning/toast/jump/updater
- `app/scene.html` — renderer, habitats, setup/settings, legend, update pill
- `app/animals/*.json` (41 packs), `app/backgrounds/*.png`, `app/icons/`
- `docs/screenshots/` — README screenshots
- `bin/grove-status`, `bin/grove-actions2pack.py`, `hooks/claude-hook.sh`
- `PROMPT-NEW-CHARACTER.md` — new character prompt (4×4 = 16 frames)
- `.github/workflows/release.yml`

## Known limits / next ideas
- Colours customisation disabled (roles/palettes data + tooling still in repo: `bin/grove-actions2pack.py`, `grove-palette-check.py`, etc. — gitignored outputs, some scripts untracked?).
- Ad-hoc signed: Gatekeeper/notifications require right-click open / installer xattr; Apple Developer ID would enable real system notifications + Sparkle 2 auto-update.
- VS Code jump selects window by folder (`code --reuse-window <cwd>`) — exact terminal tab inside VS Code not selected (would need Accessibility API or a VS Code extension).
- Terminal.app/jump uses tty matching; iTerm2 script mirrors it (not tested here — iTerm not installed).
- Sparkle: integrate once Developer ID exists (see SPEC/README update section).
- Tracking: only agent terminals by design; if a new agent CLI appears add keyword in Swift `syncAgentProcesses` + `applyTerminalScan`.

## Gotchas
- `~/.grove/config.json` is per-user; keep `setupDone`, `theme`, `favorites`, `assign`.
- Release workflow builds on `macos-latest` (arm64) — Apple Silicon only.
- GitHub repo `Pantas-bd/grove-terminal-manager` was deleted; only `ridha-nm` exists.
- `.env` / SpriteCook key is gitignored, not needed by the app.
