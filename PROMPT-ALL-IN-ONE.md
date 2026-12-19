# One-go prompt — all animals + themed backgrounds (Nano Banana)

Paste everything below into Gemini (Nano Banana). It generates every animal 2×2 action sheet and every theme background in one session, in one consistent style.

---

```text
You are a pixel-art character & environment designer using Nano Banana (Gemini
image generation). I am building "Pixel Grove", a cozy pixel-art menu bar app.
Work through EVERY item in the lists below in one session, one image per item,
in the exact order given. Do not stop early, do not skip items, do not merge two
animals into one image.

## GLOBAL STYLE (applies to every image)

- Cute / kawaii is the TOP requirement. Chibi proportions — big head, small body,
  HUGE sparkling eyes with highlights, round fluffy face, tiny smile or tongue,
  rosy cheeks, stubby paws, soft warm palette, clean dark outline (1-2px est).
- Pixel art, crisp chunky pixels, no anti-aliased blur, no text, no logos.
  Reference quality target: cute orange tabby kitten 2x2 sheet (big eyes, yarn
  ball, waving paw, jump with sparkles).
- Original designs only — never copy a copyrighted character.
- Keep the same palette warmth and lighting across every animal and background
  so they all sit together in one app.

## PART 1 — ANIMAL 2x2 ACTION SHEETS (one image per animal)

For EACH animal generate ONE 128x128 image, transparent background, a 2x2 grid
of four separate poses of the SAME super cute chibi animal, each pose in its own
64x64 cell with clear empty margins, same character / same size / same ground
baseline / same palette in all four cells:
  top-left     = IDLE      (resting / sitting / sleeping / gentle breathing)
  top-right    = WORKING   (a clear busy action WITH a prop or motion)
  bottom-left  = NEEDS YOU (wants attention: wide eyes, waving paw, hopping,
                            tapping the viewer, puffing cheeks)
  bottom-right = DONE      (celebrating: jumping, arms up, sparkles/hearts,
                            big happy eyes, proud pose)
FOUR DIFFERENT ACTIONS — never repeat a pose. No speech bubbles (the app adds
them). Inspect the result: if a cell is empty, cut off, off-model, not cute, or
repeats another cell's action -> regenerate it before moving on.

Prompt template to use for each animal:
"Pixel art sprite sheet, 2x2 grid of four separate poses of the SAME super cute
chibi <ANIMAL>, kawaii, big sparkling eyes, fluffy round face, rosy cheeks, each
pose in its own 64x64 cell with clear empty margins between poses, 128x128 image,
transparent background. Top-left: <idle>. Top-right: <working>. Bottom-left:
<attention>. Bottom-right: <done>. Clean dark outlines, cozy warm palette,
consistent character, pixel art, no text, no grid lines."

### Animals (in this order) — use these four actions for each

1.  sprout critter — round cream critter with a green sprout leaf on its head
    idle: sitting sleepy | working: digging with a tiny trowel (dirt particles)
    attention: waving leaf + paw | done: jumping with sparkles
2.  thunderpuff — round fluffy yellow electric cloud creature, lightning ears, spark tail
    idle: curled resting | working: zapping a small lightning spark
    attention: puffed cheeks, waving | done: victory jump with electric stars
3.  cat — orange tabby kitten, pink ears, white chest
    idle: sitting looking forward | working: batting a pink yarn ball
    attention: one paw raised waving | done: jumping happily with yellow sparkles
4.  dog — golden retriever puppy, floppy ears
    idle: sitting wagging tail | working: digging / chewing a bone
    attention: barking with paw up | done: jumping with a bone + hearts
5.  mermaid — long pink hair, teal fish tail, shell top
    idle: floating serenely | working: combing hair / sorting pearls
    attention: waving with tail splash | done: twirling with hearts
6.  kitten — smaller fluffy cream kitten
    idle: curled up | working: pouncing a toy mouse
    attention: paw up meowing | done: happy roll with stars
7.  puppy — floppy-ear brown puppy
    idle: sitting tilt-head | working: pulling a rope toy
    attention: barking hop | done: jump with hearts
8.  rabbit — white/tan bunny, long ears
    idle: sitting nose twitch | working: hopping / nibbling a carrot
    attention: paw up waving | done: jumping with stars
9.  hamster — round golden hamster, chubby cheeks
    idle: sitting | working: stuffing sunflower seed in cheeks
    attention: paws up waving | done: spinning wheel joy with sparkles
10. guinea pig — tri-colour guinea pig
    idle: resting | working: nibbling lettuce
    attention: squeaking up on tiptoe | done: popcorning jump
11. mouse — tiny grey mouse, big round ears, pink tail
    idle: sitting | working: nibbling cheese
    attention: waving tiny paw | done: happy hop with crumb
12. rat — friendly pet rat
    idle: sitting | working: foraging a berry
    attention: standing up waving | done: jump with sparkle
13. ferret — long slinky ferret
    idle: curled | working: tunneling / chasing a ball
    attention: popping up waving | done: happy dance
14. parrot — colourful red-blue parrot
    idle: perched | working: cracking a seed with beak
    attention: wing raised calling | done: wings-up cheer with sparkles
15. budgie — small blue-yellow budgie
    idle: perched | working: pecking millet spray
    attention: chirping wing wave | done: happy flutter
16. goldfish — orange goldfish in a little round bowl
    idle: floating in bowl | working: blowing bubbles around bowl
    attention: peeking over rim | done: bowl-up splash with hearts
17. capybara — calm brown capybara, sleepy eyes
    idle: sitting in grass | working: munching grass / hot-spring soak
    attention: looking up, small wave | done: happy bounce with sparkles
18. koala — grey koala, fluffy ears, big nose
    idle: sitting sleepy | working: munching eucalyptus leaves
    attention: paw raised wave | done: happy hug sparkle
19. panda — chubby black-white panda
    idle: sitting | working: munching bamboo
    attention: paw up waving | done: rolling jump with hearts
20. red panda — rusty red panda, striped bushy tail
    idle: curled | working: climbing a bamboo stalk
    attention: waving paw | done: tail-fluff jump with sparkles
21. llama — fluffy cream llama, long neck
    idle: standing | working: carrying a tiny pack / nibbling hay
    attention: leaning head for pat, smiling | done: proud prance with stars
22. alpaca — fluffy white alpaca, round face
    idle: sitting | working: munching grass
    attention: hop wave | done: joyful jump with hearts
23. fox — orange fox, white chest, fluffy tail
    idle: sitting | working: pouncing a butterfly
    attention: waving tail, paw up | done: proud jump with leaf sparkles
24. squirrel — brown squirrel, bushy tail
    idle: sitting | working: cracking an acorn
    attention: waving paw | done: acorn-cheer jump with stars
25. hedgehog — round hedgehog
    idle: curled ball | working: carrying an apple on spines
    attention: peeking up waving | done: happy roll with sparkles
26. raccoon — grey raccoon, mask stripes
    idle: sitting | working: washing a berry
    attention: paw up wave | done: happy jump with stars
27. otter — playful sea otter
    idle: floating | working: cracking a clam on its belly
    attention: waving flipper | done: splash jump with hearts
28. bear — round brown bear
    idle: sitting | working: scooping honey pot
    attention: paw raised wave | done: happy hug-jump with stars
29. deer — gentle fawn with spots
    idle: standing | working: nibbling grass / berries
    attention: ear flick + step forward | done: joyful leap with sparkles
30. elephant — cute baby elephant
    idle: sitting | working: spraying water with trunk
    attention: trunk wave + ears flapping | done: happy jump with bubbles
31. lion — fluffy baby lion
    idle: sitting | working: pouncing / tossing a ball
    attention: paw up roar | done: proud cheer jump
32. tiger — orange striped baby tiger
    idle: sitting | working: pouncing on a toy
    attention: paw wave | done: cheer jump with stars
33. penguin — round baby penguin
    idle: standing | working: sliding on belly
    attention: flipper wave | done: happy flop with sparkles
34. moonmoth — fluffy pastel moth with crescent wings
    idle: resting on leaf | working: dusting wings with moon sparkles
    attention: fluttering wing wave | done: happy loop with stars
35. emberling — small orange lizard with flame tail
    idle: sitting | working: breathing a tiny flame
    attention: wagging flame tail, paw up | done: proud flame flare jump
36. leafsprout — small green bulb dino with leaves on back
    idle: sitting | working: growing extra leaves
    attention: waving leaf-paw | done: happy spin with leaf sparkles
37. bubbleshell — tiny blue turtle with bubble shell
    idle: resting | working: blowing bubbles
    attention: flipper wave | done: shell-sparkle jump
38. dragon — cute baby pastel dragon
    idle: curled | working: puffing a tiny smoke ring
    attention: wing wave | done: joyful flap jump with stars
39. unicorn — fluffy baby unicorn, rainbow mane
    idle: standing | working: sprinkling rainbow sparkles
    attention: hoof wave / head tilt | done: gallop leap with hearts
40. robot — tiny round friendly robot
    idle: standby | working: beeping antenna, sorting gears
    attention: waving bent arm | done: happy antenna sparkle dance
41. mini-reid — crimson six-limbed imp, lavender leaf ears, navy feelers, cobalt claws, blank white eyes, dark curved skin lines, blue shield emblem
    idle: gentle breathing + feelers sway | working: juggling a glowing thread ball with four arms
    attention: waving a blue claw + alert hop | done: happy jump with sparkles

If I ask for more animals later, use the same 4-action rule and same style.

## PART 2 — THEME BACKGROUNDS (one image per theme)

For EACH theme generate ONE 400x560 portrait pixel-art background, full bleed,
NO characters, NO text, NO UI buttons, NO speech bubbles. The app draws its
own tile cards in the middle (rows starting y≈104) — keep the middle/lower area
calm and readable (not busy) so characters and dark label chips stay legible.
Horizon sits around y≈100. Match these palettes:

1. GARDEN — cozy twilight farm
   sky bands top->bottom: #0c1029 #111638 #171c44 #1f2250 #2a275c #382c68 #4a3374 #603b7c #7a4682
   rolling dark hills #1b3447 #183f45 #1c4a44; grass ground #2f5d46 with lighter #3c7254
   and darker #244a3a tufts; tiny wildflowers pink #f0a8c4, yellow #ffe08a, lilac #b9a8ff.
   Dreamy crescent moon top-left, twinkling stars, fireflies drifting, soft misty hills.
2. OCEAN — underwater
   water bands: #041a2a #062534 #083244 #0a4054 #0d4f63 #106073 #147383 #1a8894 #22a0a5
   distant coral reef silhouettes #09303f #0c3d4b #0f4c55; sandy seabed #c9a56e with
   #dcbc88 highlights and #b08c58 pebbles; god rays from the surface, rising bubbles,
   gentle seaweed swaying at the edges, cozy warm sand.
3. COZY — warm living room at night
   wall in warm plum-terracotta bands #241726 #2e1c2e #3a2334 #482b3b #5a3642 #6d4148
   #8a5a3c..; wooden plank wall, night window with stars & crescent moon + curtains,
   warm lamp glow, wooden floorboards #8a5a3c lighter #a06d49 darker #74492f,
   soft rug, potted plant, bookshelf, snug and inviting.
4. MEADOW — sunset pocket-creature meadow
   sunset sky: #1d2b53 #2a3b6b #3f5687 #5c74a0 #8291b5 #b39daa #d8ae9a #efc08f #f8dca8
   soft hills #3f6b57 #2f5a48 #28503f; lush green grass #4f9a5a with #68b56c blades
   and #3f854d tufts; wildflowers, tall grass tufts, distant clouds, fluffy warm light.
5. SPACE — moon base
   deep space bands: #070617 #0c0a24 #120f33 #191543 #221b54 #2c2165 #382a76 #463385 #564094
   dense twinkling stars, a ringed pastel planet #b78ef0 #e0c2ff #9b74d6 with gold rings,
   cratered lavender regolith ground #38325f with #4a4382 highlights, floating motes.

## OUTPUT CHECKLIST

After each image: confirm (1) 2x2 with 4 DIFFERENT actions for animals or full
background for themes, (2) cute, (3) transparent background for animals, (4) no
text, (5) consistent style. Then immediately continue with the next item in the
list until ALL 41 animals and ALL 5 backgrounds are done. List the completed
items at the end.
```

---

Conversion after generation: save animal sheets to `generated/<name>-actions/sprite.png` (2×2 128px → 4 cells 64×64) and ask Claude to build the pack; backgrounds go to `generated/backgrounds/<theme>.png`.
