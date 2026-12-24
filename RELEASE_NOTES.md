# Release Notes

User-facing notes for every release. **Adding a release:** add the new `## vX.Y.Z` section at the top, bump `CFBundleShortVersionString` in `app/Info.plist`, commit, then `git tag vX.Y.Z && git push origin vX.Y.Z`. GitHub Actions publishes `Grove.zip` + `SHA256.txt` and uses the matching section below as the GitHub Release body.

## v0.2.6 — 2026-12-24

**New**
- Notifications have an X in the top right. Click it to close the notification right away without jumping to the terminal.

**How to update**
- Already running v0.2.3 or later: click the `↑ UPDATE v0.2.6 AVAILABLE — CLICK TO INSTALL` bar in the popup (or `./update.sh` in your clone).

## v0.2.5 — 2026-12-21

**Fixes**
- Updates are now automatic: Grove checks for a new version in the background every 15 minutes and whenever you open the popup, so the `↑ UPDATE` button appears on its own. Click it once to install.
- Includes everything from v0.2.4: menu bar icon stays visible, clicking a notification no longer closes your VS Code terminal, and Grove uses about 1% CPU when idle.

**How to update**
- Already running v0.2.3/v0.2.4: click the `↑ UPDATE v0.2.5 AVAILABLE — CLICK TO INSTALL` bar in the popup (or `./update.sh` in your clone).

## v0.2.4 — 2026-12-21

**Fixes**
- Menu bar icon no longer disappears after using Grove for a while.
- Clicking a notification no longer closes your VS Code terminal and opens a new one.
- Much lighter on your Mac: idle CPU drops from about 10–20% to about 1%, and animation pauses while the popup is closed.

**How to update**
- Already running v0.2.3: click the `↑ UPDATE v0.2.4 AVAILABLE — CLICK TO INSTALL` bar in the popup (or `./update.sh` in your clone).

## v0.2.3 — 2026-12-19

**New**
- New animal **mini-reid** with its own space mini-habitat: starfield, ringed planet and lunar ground.
- 41 built-in animals (4 states × 4 frames each).
- README now shows screenshots of the garden, space and ocean looks.

**Fixes**
- Animals no longer float above the ground — each animation state sits on the tile ground line.
- Underwater animals (mermaid, otter, bubbleshell) no longer draw a ground shadow.

**How to update**
- Already running v0.2.2: click the `↑ UPDATE v0.2.3 AVAILABLE — CLICK TO INSTALL` bar in the popup (or `./update.sh` in your clone).

## v0.2.2 — 2026-12-19

**Fixes**
- Fixed the app bouncing/pulsing in the Dock and refusing clicks — the updater could re-install itself in a loop every few seconds.
- Nothing changes in how you use Grove; settings, animals and backgrounds carry over.

**How to update**
- Already running v0.2.0/v0.2.1: click the `↑ UPDATE v0.2.2 AVAILABLE — CLICK TO INSTALL` bar in the popup (or `./update.sh` in your clone).

## v0.2.1 — 2026-12-19

**Fixes**
- Updating no longer leaves the app broken mid-install (new version is copied and verified first, then swapped in atomically).
- Installer is fully self-contained inside `Grove.app`.

## v0.2.0 — 2026-12-19

**New**
- Built-in updates: Grove checks for a new release once a day and shows `↑ UPDATE vX.Y AVAILABLE — CLICK TO INSTALL` above the legend. One click downloads, verifies SHA-256 and restarts on the new version.
- Releases now ship `Grove.zip` + `SHA256.txt`.

## v0.1.0 — 2026-12-19

**First release**
- macOS menu bar app that shows every agent terminal (Claude Code, Claude Flash, Codex, Gemini, Aider, OpenCode, Cursor, Goose, Cline) as a pixel-art creature in its own mini habitat.
- 40 animals, 5 backgrounds (garden, ocean, cozy, meadow, space), per-animal mini habitats (ocean, cozy, tree, bamboo, ice, lab, wild meadow).
- Click a worker → jumps to its VS Code / Terminal.app / iTerm2 window.
- Notification toasts with the terminal's animated animal + project name; click to jump.
- Pick a background and top-3 favourite animals in SETTINGS; favourites rotate across terminals; pencil (✎) on a tile sets that terminal's animal.
- Only agent terminals are tracked — plain shells are ignored.

**Install**
```sh
git clone https://github.com/ridha-nm/grove-terminal-manager.git
cd grove-terminal-manager && ./install.sh
```
