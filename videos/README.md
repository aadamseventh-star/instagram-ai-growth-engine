# Shorts made with the zach-d-films skill

| Folder | Question |
|---|---|
| `knight-vs-train` | Could a knight's armor stop a train? |
| `coin-vs-train` | Could one tiny coin derail a train? |
| `jump-in-train` | If you jump inside a moving train, where do you land? |
| `knight-get-up` | Could a knight in full armor get back up? |
| `knight-vs-lightning` | Would a knight's armor save you from lightning? |
| `trex-chase` | If a T. rex chased you, could you outrun it? |
| `hole-through-earth` | What if you jumped into a hole straight through the Earth? |
| `hold-a-fart` | What if you held in a fart forever? |
| `earth-stops-spinning` | What if the Earth suddenly stopped spinning? |

Each folder is a full project: link the kit (`ln -s ../../.claude/kit/node_modules node_modules`), check stills
(`node render.mjs stills 1,5,9 out`), then `node render.mjs video silent.mp4 30`. `sfx-batch.py <coin|jump|getup|lightning|trex|hole|fart|stop>`
writes `audio/mix.wav` (voice, effects and music) for all but the first. `knight-vs-train/README.md` has the full command list.

Sources for the facts: Met Museum "Arms and Armor: Common Misconceptions" (suit 20-25 kg, less than a firefighter's gear,
Boucicaut on the ladder), Snopes and Live Science (coins and trains), Physics StackExchange and the National Lightning
Safety Institute notes quoted there (armor is not a true Faraday cage).

T. rex: Sellers et al. 2017, PeerJ 3420 (simulated running overloads the leg bones; a computer model, about 12 mph).
Hole: Klotz 2015, arXiv 1308.1342 (38 min 11 s with a realistic Earth, over 17,000 mph at the center).
Fart: Hackensack Meridian Health, Live Science (some gas is absorbed into the blood and breathed out; expert
commentary, not a controlled study). Earth stops: Smithsonian "How Things Fly", Astronomy.com (about 1,037 mph at the
equator, zero at the poles).
