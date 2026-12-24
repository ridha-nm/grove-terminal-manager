# Pixel Grove — terminal manager

macOS menu bar app. Click the icon → a small pixel-art world where every tracked agent terminal is a cute creature in its own mini habitat.

- **working** — busy animation, green `WORKING` chip
- **needs you** — hopping, yellow `!` bubble (Claude permission prompt / waiting for input)
- **done** — happy pose, mint `✓` bubble (Claude stopped)
- **idle** — resting, `z z` (agent terminal open but not working)

Click a worker tile → jumps to its terminal (VS Code, Terminal.app, iTerm2). Click the ✎ pencil on a tile → pick that terminal's animal. The menu bar icon shows `N!` when workers need you, `N` while working. When a worker needs attention or finishes, a clickable toast (with that terminal's animated animal) shows the **project name** and what happened; click it to jump to that terminal, or click the X in its top right to close it without jumping.

Only agent terminals are tracked (Claude Code / Claude Flash / other agent CLIs); plain shells are ignored. State lives in `~/.grove/workers/*.json` on your Mac — no terminal output text is stored, only project name, title (truncated), state, cwd, tty.

## Screenshots

<p align="center">
  <img src="docs/screenshots/garden.png" width="360" alt="Pixel Grove — garden theme with agent terminals tracked as animals in mini habitats">
</p>
<p align="center">
  <img src="docs/screenshots/space.png" width="360" alt="Pixel Grove — space theme with mini-reid in its space habitat">
  <img src="docs/screenshots/ocean.png" width="360" alt="Pixel Grove — ocean theme">
</p>

## Built in

- **41 animals** with 4-frame actions: sprout critter, thunderpuff, mermaid, cat, dog, kitten, puppy, rabbit, hamster, guinea pig, mouse, rat, ferret, parrot, budgie, goldfish, capybara, koala, panda, red panda, llama, alpaca, fox, squirrel, hedgehog, raccoon, otter, bear, deer, elephant, lion, tiger, penguin, moonmoth, emberling, leafsprout, bubbleshell, dragon, unicorn, robot, mini-reid.
- **Mini habitats** drawn inside each worker tile (app background untouched):
  - Ocean — mermaid, otter, bubbleshell: water, sand, coral, seaweed, bubbles
  - Cozy — cat, dog, kitten, puppy, hamster, guinea pig, mouse, rat, ferret, goldfish: wooden floor, pet mat, pillow
  - Tree — parrot, budgie, koala: sky, canopy, branch perch
  - Bamboo grove — panda
  - Icy area — penguin: icebergs, snow, igloo
  - Lab — robot: lab walls, bench with beakers, monitor
  - Space — mini-reid: starfield, ringed planet, lunar ground
  - Wild meadow — all other animals: grass, blades, wildflowers
- **5 backgrounds/themes**: garden (default), ocean, cozy, meadow, space — chosen in SETTINGS or via the THEME button; stored in `~/.grove/config.json`.
- **Custom animals**: drop packs in `~/.grove/animals/*.json` (same name overrides a built-in); loaded when Grove restarts.
- **Animals**: SETTINGS → choose up to 3 favourite animals (generic top 3). Terminals rotate through them in a stable order (project, then id) unless a terminal has a manual choice from its ✎ pencil. Empty state shows favourite #1. Changing background never changes animals.
- **Notifications**: top-right toast with the terminal's animated animal, project name and detail; click to jump, X to close, or it closes itself after about 6 seconds; in-app (no signing needed).
- **Light on the Mac**: idle CPU ~0.1–1.4% (down from 10–20%); animal data cached; UI pushed only on change; animation pauses when the popup is closed and runs at 30fps while open; background scans every 10s (Terminal.app scan skipped when Terminal isn't running).
- **Built-in updates**: checks the latest GitHub Release on launch, every 15 minutes while running, and when the popup opens; shows `↑ UPDATE vX.Y AVAILABLE — CLICK TO INSTALL` in the popup; click downloads, verifies SHA-256, swaps the app and reopens. Stops checking once an update is available.

## Install (macOS, Apple Silicon)

One-time:

```sh
git clone https://github.com/ridha-nm/grove-terminal-manager.git
cd grove-terminal-manager
./install.sh
```

- Builds `Grove.app`, installs to `/Applications`, installs the Claude Code hooks + `grove-status` CLI into `~/.grove/`, restarts the app.
- Needs Claude Code logged in. First-run wizard lets you pick a background and top-3 animals; SETTINGS reopens it anytime.
- Installer clears the quarantine flag automatically.

Update:

```sh
cd grove-terminal-manager && ./update.sh     # git pull + reinstall
```

or just click the update bar inside the app when a new release exists (Grove checks automatically).

## Files

- `app/GroveApp.swift` — menu bar app (AppKit `NSStatusItem` + `NSPopover`, WKWebView, notifications/toasts, jumps, window/process scanning, updater)
- `app/scene.html` — pixel renderer: themes, mini habitats, animals, setup/settings, legend, update bar (no dependencies, no network)
- `app/animals/*.json` — 41 built-in animal packs (4 states × 4 frames)
- `app/backgrounds/*.png` — 5 theme backgrounds
- `app/icons/` — menu bar + app icon
- `bin/grove-status` — writes worker state files (python3, stdlib only)
- `hooks/claude-hook.sh` — Claude Code hook bridge (`$1` = event name, JSON on stdin)
- `bin/grove-actions2pack.py` — convert a 4×4 (16-frame) or 2×2 sheet into an animal pack
- `docs/screenshots/` — README screenshots (garden, space, ocean)
- `PROMPT-NEW-CHARACTER.md` — Gemini prompt to generate a new 4×4 character sheet (description or reference image)
- `build.sh`, `install.sh`, `update.sh`, `.github/workflows/release.yml`

## State model

`~/.grove/workers/<id>.json`, id = terminal tty (e.g. `ttys003`) so hooks and the process scan agree on the same worker.

```json
{"id":"ttys003","kind":"claude","state":"attention","project":"Terminal Manager",
 "title":"Claude needs permission for Bash","cwd":"/Users/me/Terminal Manager",
 "tty":"/dev/ttys003","app":"vscode","since":1734600000000,"started":1734599980000,"pid":1234}
```

Config `~/.grove/config.json`: `theme`, `favorites` (top 3), `assign` (per-terminal animal from pencil), `setupDone`. Colour customisation is disabled; animals use their original colours.

Dev: `GROVE_DEV_WINDOW=1 ./dist/Grove.app/Contents/MacOS/Grove` opens the popup UI in a normal window; `GROVE_DEV_WINDOW=1 GROVE_TEST_JUMP=<worker-id> ./dist/Grove.app/Contents/MacOS/Grove` fires click-to-jump on launch.
