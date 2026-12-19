# Pixel Grove — terminal manager

macOS menu bar app. Click the icon → a small pixel-art habitat where every open terminal (plain shell or Claude Code) is a little character:

- **working** — busy animation, green `WORKING` chip
- **needs you** — hopping, yellow `!` bubble (Claude permission prompt, failed command)
- **done** — happy pose, mint `✓` bubble (Claude stopped / command finished)
- **idle** — resting, `z z` (shell prompt sitting there)

Click a worker → jumps to its terminal (Terminal.app, iTerm2, VS Code window). The menu bar icon shows `N!` when workers need you, `N` while working. When a worker needs attention or finishes, a clickable toast (or system notification on signed builds) shows the **project name** and what happened; click it to jump to that terminal.

Personal only: state lives in `~/.grove/workers/*.json` on your Mac. No output text is stored — only project name, command/prompt title (truncated), state, cwd, tty.

## Themes

Click the **theme button** (top-left in the popover) to cycle, or set `theme` in `~/.grove/config.json`:

| theme | vibe | default animal |
|---|---|---|
| `garden` | cozy twilight farm | sprout critter |
| `ocean` | underwater, light rays, bubbles, sand | mermaid |
| `cozy` | warm living room, plank wall, window, floorboards | cat |
| `wild` | sunset pocket-creature meadow | puff |
| `space` | moon base, ringed planet, stars | critter |

## Animals & customisation

Bundled packs (`app/animals/`): mermaid, cat, dog, puff (+ built-in critter). Each pack = 4 animated states × frames, palette, recolour roles, named variants. Load more by dropping JSON in `~/.grove/animals/<name>.json` — `PROMPT-FOR-GEMINI.md` has a ready prompt to generate new animal animation packs with Gemini.

In the popover:
- **click** a worker → jump to terminal
- **right-click** a worker → cycle its animal for that project (writes `config.json`)
- **theme button** → cycle theme (writes `config.json`)

In `~/.grove/config.json`:

```json
{
  "theme": "ocean",
  "assign": { "Terminal Manager": "mermaid", "pantas-web": "cat" },
  "customize": {
    "mermaid": { "variant": "ocean", "roles": { "skin": "#8a5a3a", "hair": "#4a90d9", "tail": "#ffd76b" } },
    "cat": { "variant": "void" }
  }
}
```

- `assign`: project folder name or terminal tty id → animal name (`"auto"` = hash by project)
- `customize.<animal>.variant`: named palette from the pack's `variants` (colourways + patterns)
- `customize.<animal>.roles.<role>`: hex colour for a role declared in the pack's `roles` (skin, hair, fur, eyes, tail…)
- `title`: optional header word after "PIXEL" (defaults to theme label)

## Install (teammates)

One-time: clone the repo and run the installer (macOS, Apple Silicon):

```sh
git clone https://github.com/ridha-nm/grove-terminal-manager.git
cd grove-terminal-manager
./install.sh
```

- Builds `Grove.app`, installs to `/Applications`, installs the Claude Code hooks + `grove-status` CLI into `~/.grove/`, restarts the app.
- Needs Claude Code logged in. Only agent terminals (Claude Code / Claude Flash / other agent CLIs) are tracked; plain shells are ignored.
- First launch of an unsigned build: the installer removes the quarantine flag automatically.

Update anytime:

```sh
cd grove-terminal-manager && ./update.sh     # git pull + reinstall
```

Tagged releases (`v*`) are built by GitHub Actions and attached as `Grove.zip` to the GitHub Release; the app zip is self-contained (`Grove.app/Contents/Resources/install.sh` installs CLI + hooks from inside the bundle).

## Updates (built-in)

- Grove checks `ridha-nm/grove-terminal-manager` latest GitHub Release once a day (or on launch if >20h since last check, or immediately with `GROVE_CHECK_UPDATE_NOW=1`).
- If a newer version exists, the popup shows an **↑ UPDATE vX.Y AVAILABLE — CLICK TO INSTALL** bar above the legend.
- Click: downloads `Grove.zip`, verifies `SHA256.txt`, extracts, then a helper script waits for Grove to quit, replaces `/Applications/Grove.app`, clears quarantine and reopens. `~/.grove/` settings/state untouched.
- Release workflow publishes `Grove.zip` + `SHA256.txt` on `v*` tags. Tag a release: `git tag v0.3.0 && git push origin v0.3.0`.

## Files

- `bin/grove-status` — writes worker state files (python3, stdlib only)
- `shell/grove.zsh` — zsh preexec/precmd/zshexit hooks
- `hooks/claude-hook.sh` — Claude Code hook bridge (`$1` = event name, JSON on stdin)
- `app/GroveApp.swift` — menu bar app (MenuBarExtra + WKWebView + toast notifications + jump)
- `app/scene.html` — pixel scenes, themes, canvas renderer (no dependencies, no network)
- `app/animals/*.json` — animal animation packs
- `PROMPT-FOR-GEMINI.md` — prompt to generate more animal packs with Gemini
- `config.example.json`, `app/Info.plist`, `build.sh`, `install.sh`

## State model

`~/.grove/workers/<id>.json`, id = terminal tty (e.g. `ttys003`) so a shell and the Claude Code session running inside it are the same worker.

```json
{"id":"ttys003","kind":"claude","state":"attention","project":"Terminal Manager",
 "title":"Claude needs permission for Bash","cwd":"/Users/me/Terminal Manager",
 "tty":"/dev/ttys003","app":"terminal","since":1734600000000,"started":1734599980000,"pid":1234}
```

Notifications: any `attention`; `done` from Claude always, shell `done` only when the command ran ≥ 5 s. Failed shell commands (non-zero exit) go to `attention`.

Dev: `GROVE_DEV_WINDOW=1 ./dist/Grove.app/Contents/MacOS/Grove` opens the popover UI in a normal window; `GROVE_TEST_JUMP=<worker-id>` fires the click-to-jump path on launch.

## Asset sources

Free pixel-art packs: https://itch.io/game-assets/free/tag-pixel-art/tag-pokemon — check each licence (CC0/CC-BY), skip fan-made copyrighted Pokémon, slice frames into the pack JSON format (see `PROMPT-FOR-GEMINI.md`).

## SpriteCook API (AI sprite generation)

1. Get a key from https://app.spritecook.ai/api-keys (free account = free credits, no card; Free plan generated assets are public).
2. Paste it into `.env` → `SPRITECOOK_API_KEY=sc_live_...` (`.env` is gitignored; never commit).
3. Run:

```sh
./bin/grove-spritecook credits          # check free credits
./bin/grove-spritecook models           # live models + costs
./bin/grove-spritecook gen --name cat --prompt "cute full-body orange tabby cat sitting, side view" --size 64 --frames 8
```

Outputs to `generated/<name>/`: `sprite.png`, `<state>.png` spritesheets (idle, working, attention, done), `manifest.json`. Costs: still sprite ~12 credits, animation from ~20 credits. Ask Claude to convert the sheets into a `~/.grove/animals/<name>.json` pack + preview.

Free packs: download directly from the website (no API key) — e.g. LuizMelo CC0 packs on itch.io, freepixel.art — unzip and ask Claude to convert.

## Gemini action sheets & backgrounds (batch)

- 2×2 action sheet (2048² RGBA, 4 different actions) → pack: `.venv/bin/python bin/grove-actions2pack.py --sheet sheet.png --name cat --label Cat --out out.json` (64×64 grid, scale 1, auto palette ≤62 colours, variants, bob frame)
- Theme backgrounds: `app/backgrounds/{garden,ocean,cozy,wild,space}.png` (400×560) — drawn by `scene.html` when present, procedural fallback otherwise.
- Generator prompt: `PROMPT-ALL-IN-ONE.md` (40 animals + 5 backgrounds).
