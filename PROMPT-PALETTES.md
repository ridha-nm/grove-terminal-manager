# Gemini prompt — safe colour options per animal

Paste into a new Gemini chat (text only, no images needed).

```text
You are a pixel-art colourist. For each animal below I list its changeable parts (roles) and example colours currently in each part.
Suggest 8 alternative HEX colours for EACH part that:

1. keep the character's warm cozy pixel-art look and make its shading (light/mid/dark) readable;
2. stay clearly separated in brightness from the FIXED dark features (outline, eyes, nose, mouth) and from the fixed face / belly / white highlights — luminance difference at least 0.05 (relative luminance 0-1),
   so never near-black and never a colour that blends into the dark outline or into white highlights;
3. are natural / cute / tasteful for that animal and its theme:
   - mermaid hair: pink, blue, gold, violet, green, red, white, teal; skin: fair, tan, brown, deep, fantasy blue/green; tail: teal, coral, gold, violet, emerald, ice-blue, etc.
   - cats/dogs: natural fur colourways (orange, cream, grey, black-charcoal that still reads, calico, cinnamon, white, golden, brown...)
   - birds: bright feather colours; fish: koi/goldfish colours; fantasy: pastel + jewel tones.
4. each colour must work for that part alone (other parts stay original).
5. Output ONLY valid JSON (no comments), this exact shape:
{ "<animal>": { "<part>": ["#rrggbb", "#rrggbb", "#rrggbb", "#rrggbb", "#rrggbb", "#rrggbb", "#rrggbb", "#rrggbb"] }, ... }
   Include every animal and every part listed (41 animals total).

Animals and their changeable parts:
- alpaca (Alpaca): fur (current: #c89588, #b08f83, #c6a495)
- bear (Bear): fur (current: #703e2d, #7b4732, #945537)
- bubbleshell (Bubbleshell): fur (current: #bee9e5, #b1e3e5, #aed5db); accent (current: #7bbad4, #7aabc2, #6faccd)
- budgie (Budgie): fur (current: #8ed0e7, #89cde6, #8ccee7); accent (current: #bd8c63, #d7a67d, #e9c68d); teal (current: #91a6a3)
- capybara (Capybara): fur (current: #764836, #7e543f, #8c5b42)
- cat (Cat): fur (current: #c46560, #974b45, #754137)
- critter (Sprout Critter): fur (current: #f1bb9e, #d6b698, #e7c49d)
- deer (Deer): fur (current: #814636, #714333, #7f533f)
- dog (Dog): fur (current: #7f503f, #bb8465, #a97354)
- dragon (Dragon): fur (current: #ddc7e5, #d7c0df, #bba0c1); skin (current: #f2d7ba); accent (current: #eac1ba)
- elephant (Elephant): fur (current: #b2cfdc, #c5d4dd, #bbcad4)
- emberling (Emberling): fur (current: #9b3a37, #823e3b, #c9453b); accent (current: #7b2e32)
- ferret (Ferret): fur (current: #c17a6b, #cc9b80, #cda78d); accent (current: #cac4a8)
- fox (Fox): fur (current: #713a2a, #8d4b33, #b15532)
- goldfish (Goldfish): fur (current: #ad6c53, #d18f67, #f7a45c)
- guinea-pig (Guinea Pig): fur (current: #7b4338, #a1614a, #eca88f); skin (current: #edd8bf, #bead8b, #d2cba2)
- hamster (Hamster): fur (current: #bf7a63, #e79a7e, #ecaa81)
- hedgehog (Hedgehog): fur (current: #aa5342, #7b4b3a, #865440)
- kitten (Kitten): fur (current: #693a35, #cb937e, #b7917e)
- koala (Koala): fur (current: #c0acae, #b9bdc0, #b8bdc0); cream (current: #cccdce)
- leafsprout (Leafsprout): fur (current: #e8f2a8, #e7f2a5, #e0eba1); skin (current: #c9af87)
- lion (Lion): fur (current: #754832, #9d5f3e, #7d553d)
- llama (Llama): fur (current: #bb866c, #e8b18e, #be9478)
- mermaid (Mermaid): hair (current: #9f4c67, #ba5871, #c2647b); skin (current: #eca29b, #f8b9ae, #e5b8a9); tail (current: #55bbb3, #4aaaac, #86c7c9)
- mini-reid (Mini Reid): fur (current: #7c324e, #be6687, #a44967); accent (current: #3a6dab, #36629f, #2b4a86); magenta (current: #b87fb8); magenta2 (current: #c67fac)
- moonmoth (Moonmoth): fur (current: #c6e2d3, #c3e5d5, #c6e4d6); accent (current: #bda9b2, #b093a0, #bb9aa4); red (current: #d4bebb, #e2c1b9, #ead0c0); cyan (current: #a9bfc6, #b5c1c5, #a5aebc); cream (current: #ced5c8)
- mouse (Mouse): fur (current: #adb3b9, #afb4ba, #aeb4b9); cream (current: #cfd3d6)
- otter (Otter): fur (current: #bd8166, #c8957a, #be896a); accent (current: #95bfcd, #7ba9b9)
- panda (Panda): fur (current: #c3999f, #d3b8ba, #d0c6cb)
- parrot (Parrot): fur (current: #ac3737, #cd3634, #d94238); accent (current: #365988)
- penguin (Penguin): fur (current: #bccfd9, #c3cdd3, #bac6ce); skin (current: #daccc6, #ba8764, #bdaea3)
- puff (Thunderpuff): fur (current: #f7ac67, #b58655, #cb9c64)
- puppy (Puppy): fur (current: #6d362c, #a54f3b, #774132)
- rabbit (Rabbit): fur (current: #6c3b34, #f7b39f, #c78469)
- raccoon (Raccoon): fur (current: #b5ada3, #d4ccc1, #beb6ab); accent (current: #bccfd2); skin (current: #b9a197)
- rat (Rat): fur (current: #b97673, #d48b84, #dc9a92); accent (current: #9d4c51)
- red-panda (Red Panda): fur (current: #79362a, #863c2d, #904431); accent (current: #c2bc98)
- robot (Robot): fur (current: #b7e5e2, #bed6d6, #add0d0)
- squirrel (Squirrel): fur (current: #733e2f, #7d4836, #9a553b)
- tiger (Tiger): fur (current: #6d4235, #895238, #c16b39)
- unicorn (Unicorn): fur (current: #e9a29f, #d18c85, #c9a29e); accent (current: #e5c3cf, #cdb8be, #a48597); skin (current: #efbfa3); blue (current: #a79fb4, #9fb8c0, #b5d1c8)
```
