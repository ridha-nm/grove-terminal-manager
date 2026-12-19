# One-go prompt — frame-by-frame animation sheets for ALL animals (Nano Banana)

Upgrade from 2×2 single-pose sheets: each animal becomes a **4×4 sheet** — 4 rows × 4 animation frames per action (16 cells). Paste everything below into Gemini.

```text
You are a pixel-art animator using Nano Banana (Gemini image generation). I am
building "Pixel Grove", a cozy pixel-art menu bar app. Generate ONE animated
action sheet per animal, for EVERY animal in the list below, in the exact order
given, in ONE session. One image per animal. Never skip, never merge two animals.

## GLOBAL STYLE — applies to every image
- CUTE / KAWAII is the TOP requirement: chibi proportions (big head, small body),
  HUGE sparkling eyes with highlights, round fluffy face, tiny smile or tongue,
  rosy cheeks, stubby paws, soft warm palette, clean dark outline (1-2px).
- Pixel art, crisp chunky pixels, no blur, no text, no logos, no grid lines.
- Original designs only — never copy a copyrighted character.
- Consistent palette & lighting across every animal so they all sit together.

## SHEET LAYOUT — 4 columns x 4 rows = 16 cells of 64x64 (square image, 1024 or 2048 px)

Each ROW is one state with FOUR animation frames left -> right that loop
smoothly (frame 4 flows back into frame 1). Each COLUMN is the next animation
step of the same action. Same character, same size, same ground baseline,
same palette in all 16 cells. Transparent background, clear empty margins
between cells. NO speech bubbles, NO text, NO numbers.

  ROW 1 — IDLE      : gentle breathing / tiny bob / blink / ear twitch / tail
                      tip sway — 4 subtle frames (resting, sitting, sleeping)
  ROW 2 — WORKING   : full busy-action cycle across the 4 frames — the prop
                      actually moves (yarn ball rolls, bone is chewed/dragged,
                      water splashes, hair is combed, honey scoops, ball bounces)
  ROW 3 — NEEDS YOU : wants the human — wide sparkling eyes, paw/wing/tail raised
                      waving up and down, small alert hop — 4 clear frames
  ROW 4 — DONE      : celebrating — squash-and-stretch jump or arms-up cheer,
                      happy closed-arc eyes, sparkles/hearts pulsing — 4 frames

Prompt template for each animal:
"Pixel art animation sprite sheet, 4x4 grid of 16 cells (64x64 each, 1024x1024),
transparent background, no text, no borders, clear margins between cells, the
SAME super cute chibi <ANIMAL> in every cell, kawaii, big sparkling eyes, fluffy
round face, rosy cheeks, consistent size and ground baseline. Row 1 IDLE: 4
frames of <idle motion>. Row 2 WORKING: 4 frames of <working action cycle
with prop>. Row 3 NEEDS YOU: 4 frames of <attention wave/hop>. Row 4 DONE:
4 frames of <celebration jump + sparkles>. Loop each row smoothly, clean dark
outlines, cozy warm palette, crisp pixel art."

## ANIMALS — in this order (idle | working cycle | attention | done)

1.  sprout critter (cream round critter, green leaf on head) — sleepy sit + leaf bob | digging with tiny trowel, dirt flying | waving leaf + paw | jump with sparkles
2.  thunderpuff (yellow electric cloud creature, lightning ears, spark tail) — curled breathing | zapping a small lightning spark | puffed cheeks wave | victory jump with electric stars
3.  cat (orange tabby kitten, pink ears, white chest) — sitting blink + tail swish | batting a pink yarn ball, ball rolls and string moves | one paw waving up/down | happy jump with yellow sparkles
4.  dog (golden retriever puppy, floppy ears) — sitting wagging tail | digging/chewing a bone, bone gets tugged | barking hop with paw | jump with bone + hearts
5.  mermaid (long pink hair, teal fish tail, shell top) — floating, hair & tail sway | combing hair / sorting pearls | waving + tail splash | twirl with hearts
6.  kitten (small fluffy cream kitten) — curled breathing | pouncing a toy mouse | paw up meowing | happy roll with stars
7.  puppy (floppy-ear brown puppy) — sitting head tilt | pulling a rope toy | barking hop | jump with hearts
8.  rabbit (white/tan bunny, long ears) — nose twitch, ear flick | hopping / nibbling carrot | paw wave | jump with stars
9.  hamster (round golden hamster, chubby cheeks) — sitting breathing | stuffing seed in cheeks | paws-up wave | spinning wheel joy with sparkles
10. guinea pig (tri-colour) — resting breathe | nibbling lettuce | tiptoe squeak wave | popcorn jump
11. mouse (tiny grey, big round ears, pink tail) — sitting ear twitch | nibbling cheese | tiny paw wave | hop with crumb
12. rat (friendly pet rat) — sitting sniff | foraging a berry | standing wave | jump with sparkle
13. ferret (long slinky) — curled breathe | tunneling / chasing ball | popping up wave | happy dance
14. parrot (red-blue) — perched head bob | cracking seed with beak | wing-raised call | wings-up cheer with sparkles
15. budgie (blue-yellow) — perched sway | pecking millet | chirping wing wave | happy flutter
16. goldfish (orange fish in round bowl) — floating bob | bubbles rising around bowl | peeking over rim | bowl splash with hearts
17. capybara (calm brown) — sleepy sit breathe | munching grass / hot-spring steam | looking up wave | happy bounce with sparkles
18. koala (grey, fluffy ears, big nose) — sleepy sway | munching eucalyptus | paw wave | happy hug sparkle
19. panda (black-white chubby) — sitting sway | munching bamboo | paw wave | rolling jump with hearts
20. red panda (rusty red, striped bushy tail) — curled breathe | climbing bamboo | paw wave | tail-fluff jump with sparkles
21. llama (fluffy cream, long neck) — standing sway | carrying tiny pack / nibbling hay | head lean smile wave | proud prance with stars
22. alpaca (fluffy white, round face) — sitting sway | munching grass | hop wave | joyful jump with hearts
23. fox (orange, white chest, fluffy tail) — sitting tail swish | pouncing a butterfly | tail wave + paw | proud jump with leaf sparkles
24. squirrel (brown, bushy tail) — sitting sway | cracking an acorn | paw wave | acorn-cheer jump with stars
25. hedgehog (round) — curled breathe | carrying apple on spines | peeking up wave | happy roll with sparkles
26. raccoon (grey, mask stripes) — sitting sway | washing a berry | paw wave | happy jump with stars
27. otter (playful sea otter) — floating bob | cracking a clam on belly | flipper wave | splash jump with hearts
28. bear (round brown) — sitting breathe | scooping honey pot | paw wave | hug-jump with stars
29. deer (fawn with spots) — standing ear flick | nibbling berries | ear flick + step forward | joyful leap with sparkles
30. elephant (cute baby) — sitting sway | spraying water with trunk | trunk wave + ear flap | happy jump with bubbles
31. lion (fluffy baby) — sitting tail swish | pouncing / tossing ball | paw-up roar | proud cheer jump
32. tiger (orange striped baby) — sitting tail swish | pouncing on toy | paw wave | cheer jump with stars
33. penguin (round baby) — standing waddle | sliding on belly | flipper wave | happy flop with sparkles
34. moonmoth (fluffy pastel moth, crescent wings) — resting wing breathe | dusting wings with moon sparkles | wing flutter wave | happy loop with stars
35. emberling (orange lizard, flame tail) — sitting tail flicker | breathing tiny flame | tail wag + paw wave | proud flame flare jump
36. leafsprout (green bulb dino, leaves on back) — sitting breathe | growing extra leaves | leaf-paw wave | happy spin with leaf sparkles
37. bubbleshell (tiny blue turtle, bubble shell) — resting breathe | blowing bubbles | flipper wave | shell-sparkle jump
38. dragon (baby pastel) — curled breathe | puffing tiny smoke ring | wing wave | joyful flap jump with stars
39. unicorn (fluffy baby, rainbow mane) — standing mane sway | sprinkling rainbow sparkles | hoof wave / head tilt | gallop leap with hearts
40. robot (tiny round friendly robot) — standby antenna blink | sorting gears, beep | bent-arm wave | antenna sparkle dance
41. mini-reid (crimson six-limbed imp, lavender leaf ears, navy feelers, cobalt claws, blank white eyes, dark curved skin lines, blue shield emblem) — gentle breathing + feelers sway | juggling a glowing thread ball with four arms | waving a blue claw + alert hop | happy jump with sparkles

## AFTER EACH IMAGE
Check: (1) 4 columns x 4 rows = 16 cells, (2) each row is 4 real animation
frames of ITS action (frame-to-frame changes visible, loops smoothly), (3) 4
rows = 4 DIFFERENT actions, (4) super cute, (5) transparent background,
(6) no text / bubbles / numbers. If any row is static or wrong -> regenerate
that sheet before continuing. Continue immediately with the next animal until
all 41 sheets are done, then list the finished animals.
```

Save sheets as `~/Downloads/gemini-01.png` … `gemini-41.png` (same order as list) — then tell Claude to convert: 4×4 split → 4 frames × 4 states, 64×64 grid, scale 1.
