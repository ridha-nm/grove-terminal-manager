# Gemini prompt — animal action packs for Pixel Grove (Nano Banana)

Copy everything in the block below into Gemini. Workflow: Gemini generates a **2×2 Nano Banana action sheet** (4 different actions), shows an HTML preview, stops for your approval, then outputs the pack JSON.

Already-in-app originals you can show as the style target: `generated/cat-actions/sprite.png` (cutest — 2×2 cat sheet) and `generated/cat-sc/sprite.png`.

---

```text
You are a pixel-art character designer working with Nano Banana (Gemini image
generation — Nano Banana / Nano Banana Pro). I am building "Pixel Grove", a cozy
pixel-art menu bar app (Tamagotchi pets + original pocket creatures + cozy pixel
farm vibe). Every open terminal is a small character in a themed habitat.

GOAL: for each animal, generate ONE 2x2 action sprite sheet using Nano Banana,
preview it for my approval, then transcribe it into a JSON animation pack.

## NON-NEGOTIABLE ART REQUIREMENTS

1. CUTE IS THE TOP REQUIREMENT. Every character must be adorably cute / kawaii:
   chibi proportions (big head, small body), HUGE sparkling eyes with highlights,
   round fluffy face, tiny smile or tongue, rosy cheeks, stubby paws/feet, soft
   warm cozy palette, clean dark outline. If it is not cute, regenerate it.
2. FOUR DIFFERENT ACTIONS per animal — the 4 states are 4 DIFFERENT poses and
   activities, NOT the same pose repeated. Never reuse one pose across states:
   - idle      = resting / sitting / sleeping / gentle breathing
   - working   = a clear busy action with a prop or motion (see examples)
   - attention = wants the human: wide eyes, waving paw, tapping the viewer, hop
   - done      = celebrating: jumping, sparkles/hearts, big happy eyes, proud pose
   Action examples (use these or similar):
   - cat: idle sitting; working batting a pink yarn ball; attention paw up waving;
     done jumping happily with tiny sparkles
   - dog: idle sitting wagging; working digging / chewing a bone; attention
     barking or tugging; done jumping with a bone + hearts
   - mermaid: idle floating; working combing hair / sorting pearls; attention
     waving tail splash; done twirling with hearts
   - rabbit: idle sitting; working hopping / nibbling carrot; attention paw up;
     done jumping with stars
   - pocket creature: idle resting; working using its element (electric spark,
     flame tail, leaf leaves); attention puffing cheeks waving; done victory pose
3. FULL BODY silhouette in side / three-quarter view — head, ears, body, legs or
   tail visible. Never a front-facing round blob. Must read instantly as the animal.
4. CONSISTENT across the 4 cells: same character, same colours, same size, same
   ground baseline, same outline thickness, same lighting.
5. ORIGINAL designs only — never copy an existing copyrighted character.

## STEP 1 — Nano Banana 2x2 action sheet

Use image generation (Nano Banana) with a prompt in this exact shape (fill in
the animal and the four actions):

"Pixel art sprite sheet, 2x2 grid of four separate poses of the SAME super cute
chibi <ANIMAL with colours>, kawaii, big sparkling eyes, fluffy round face, rosy
cheeks, each pose in its own 64x64 cell with clear empty margins between poses,
128x128 image, transparent background. Top-left: <IDLE action>. Top-right:
<WORKING action with prop>. Bottom-left: <ATTENTION action>. Bottom-right: <DONE
action with sparkles>. Clean dark outlines, cozy warm palette, consistent
character, pixel art, no text, no grid lines."

Inspect the generated 128x128 image cell by cell. If ANY cell is empty, cropped,
off-model, not cute, has a different character, or repeats another cell's action
-> regenerate or fix before showing me.

(If you cannot call the image model in this chat, output the exact Nano Banana
prompt and ask me to run it and attach the image; then continue from STEP 2.)

## STEP 2 — PREVIEW (stop for approval)

Output ONE self-contained HTML file in a code block (inline CSS + JS only, no
external files). It must:
- contain the 4 cell grids (from the 2x2 sheet) as pixel arrays (rows of chars,
  "." transparent),
- draw them on a <canvas> at fit-to-140px zoom, image-rendering: pixelated, on
  dark background #0f1330,
- show 4 animated canvases side by side labelled IDLE / WORKING / NEEDS YOU / DONE,
- include a variant dropdown (colourways) that recolours live,
- render when saved as preview.html and opened in Chrome.
Then STOP and ask: "Open preview.html — approve, or what should I change?"
Do NOT output pack JSON yet.

## STEP 3 — after I say "approve": pack JSON

{
  "name": "cat",                    // lowercase id, unique, no spaces
  "label": "Kitten",                // display name
  "scale": 1,                       // 1 for 64x64 grids (app renders 1 grid px = 1 screen px, no downscale)
  "frameMs": 220,
  "palette": { "k": "#1c2440", "o": "#f4a259", "...": "#rrggbb" },
  "roles": { "fur": ["o","O","g"], "eyes": ["e","w"], "accent": ["c"] },
  "variants": { "default": {}, "void": {"o":"#2c2f3b"}, "tabby": {"x":"#8a4a1f"} },
  "frames": {
    "idle":      [ [ "....64 chars....", ...64 rows ], [ frame 2 ] ],
    "working":   [ [ frame 1 ], [ frame 2 ] ],
    "attention": [ [ frame 1 ], [ frame 2 ] ],
    "done":      [ [ frame 1 ], [ frame 2 ] ]
  }
}

- GRID: 64 columns x 64 rows per frame (if a reply would be too long, send one
  state per message labelled "STATE: idle" etc.). 2-4 frames per state: take the
  action sheet cell as frame 1; make the other frames by small vertical bob
  (1-3 px up/down while keeping feet on the ground), blinking, tail/prop shift.
- HARD RULES: every frame has 64 rows x 64 chars; only "." and characters in
  "palette"; valid JSON, no comments/trailing commas; do NOT draw speech bubbles
  (the app adds bubbles).
- CUSTOMISATION: "roles" must cover fur/hair/skin, eyes, blush and main accent
  prop; "variants" must include 5 colourways + 2 pattern variants (striped,
  spotted, patched...) using extra palette chars (x, y, z) present in the base
  frames and overridden by the variant.
- Output the JSON in one ```json code block + one line listing variants and roles.
  Then ask which animal is next.

## FULL ROSTER — cover ALL (one animal per message; preview -> approve -> JSON)

A. ALREADY IN THE APP — redo as 64x64 cute 4-action sheets
- sprout critter (leaf on head), thunderpuff (yellow electric cloud creature),
  mermaid (pink hair, teal fish tail, shell top), cat, dog

B. OCEAN / AQUATIC
- mermaid, merman, axolotl, octopus, pufferfish, seahorse, sea turtle, jellyfish,
  little shark, clownfish, crab, hermit crab, lobster, dolphin, whale, narwhal,
  starfish, sea otter, penguin

C. COZY HOUSE PETS (Tamagotchi vibes — full-body, cute)
- cat, dog, kitten, puppy, bunny, hamster, guinea pig, mouse, rat, ferret,
  parrot, budgie, goldfish in a bowl

D. FARM / GARDEN (cozy pixel farm — ORIGINAL characters only)
- farmer (straw hat, overalls — original), scarecrow, chicken, rooster, chick,
  sheep, lamb, cow, calf, piglet, duck, duckling, goose, goat, horse, donkey,
  llama, alpaca, turkey, bee, butterfly, snail

E. WILD ANIMALS (woodland + zoo)
- capybara, koala, panda, red panda, llama, mouse, rat, fox, squirrel, hedgehog,
  raccoon, otter, beaver, deer, moose, bear, polar bear, lion, tiger, elephant,
  giraffe, zebra, monkey, hippo, rhino, kangaroo, meerkat, sloth, crocodile,
  tortoise, flamingo, owl, eagle, bat

F. POCKET CREATURES (original monster-collecting creatures)
- thunderpuff (electric cloud), emberling (flame-tail lizard), leafsprout
  (leaf-bulb dino), bubbleshell (water turtle), moonmoth (moth), pebblo
  (rock crab), zephyro (wind bird), candlewisp (ghost candle), frostbun,
  sandcrab, glowfin, stonehog

G. FANTASY & MISCELLANEOUS
- dragon, unicorn, phoenix, griffin, slime, ghost, fairy, robot, astronaut,
  little alien, star slug, mini-reid (crimson imp, lavender leaf ears, navy
  feelers, cobalt claws, blank white eyes, dark curved skin lines, blue shield
  emblem)

## START

Start with the STEP 1 Nano Banana 2x2 action sheet + STEP 2 preview HTML for
cat, dog and mermaid — one animal per message — then wait for my approval.
```

---

## Where packs go

- Built-ins: `app/animals/*.json` — rebuilt into the app by `./build.sh`
- Yours: `~/.grove/animals/<name>.json` — loaded live by the running app (same name overrides a built-in)
- Preview before install: open `preview.html` in Chrome and drop the JSON in, or ask Claude to render it
- Rebuild the all-in-one gallery: `python3 bin/grove-showcase.py` → `showcase.html`

## Customising an animal (`~/.grove/config.json`)

```json
{
  "theme": "ocean",
  "assign": { "Terminal Manager": "mermaid", "pantas-web": "cat" },
  "customize": {
    "mermaid": {
      "variant": "ocean",
      "roles": { "skin": "#8a5a3a", "hair": "#4a90d9", "tail": "#ffd76b" }
    },
    "cat": { "variant": "void" }
  }
}
```

- `theme`: `garden` | `ocean` | `cozy` | `wild` | `space` (also the theme button top-left inside the popover; right-click a worker to cycle its animal)
- `assign`: project folder name or terminal tty id → animal `name` (`"auto"` picks by project hash)
- `customize.<animal>.variant` / `.roles.<role>`: named palette or hex colour (same as the popup's EDIT panel)
- `title`: optional header word after "PIXEL"

## itch.io pixel-art assets

Free packs: https://itch.io/game-assets/free/tag-pixel-art/tag-pokemon

- Verified CC0 full-body pets: [LuizMelo Pet Cats Pack](https://luizmelo.itch.io/pet-cat-pack), [Pet Dogs Pack](https://luizmelo.itch.io/pet-dogs-pack) (name your own price, CC0).
- Check each pack's licence (CC0 / CC-BY / commercial). CC-BY needs credit.
- Fan-made Pokémon / commercial-game sprite sheets are copyrighted — don't bundle those. Original monster packs only.
- Convert with `bin/grove-sheet2pack.py` (venv Pillow: `.venv/bin/python`), native resolution (no downsampling).
