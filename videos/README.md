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
| `fall-without-parachute` | What if you fell out of a plane with no parachute? |
| `tiny-black-hole` | What if a tiny black hole hit you? |
| `ocean-vanishes` | What if the ocean vanished while you were swimming? |
| `cube-earth` | What if Earth was a cube? |
| `whale-on-street` | What if a blue whale landed on your street? |

Each folder is a full project: link the kit (`ln -s ../../.claude/kit/node_modules node_modules`), check stills
(`node render.mjs stills 1,5,9 out`), then `node render.mjs video silent.mp4 30`. `sfx-batch.py <coin|jump|getup|lightning|trex|hole|fart|stop|fall|bhole|ocean|cube|whale>`
writes `audio/mix.wav` (voice, effects and music) for all but the first. `knight-vs-train/README.md` has the full command list.

Sources for the facts: Met Museum "Arms and Armor: Common Misconceptions" (suit 20-25 kg, less than a firefighter's gear,
Boucicaut on the ladder), Snopes and Live Science (coins and trains), Physics StackExchange and the National Lightning
Safety Institute notes quoted there (armor is not a true Faraday cage).

T. rex: Sellers et al. 2017, PeerJ 3420 (simulated running overloads the leg bones; a computer model, about 12 mph).
Hole: Klotz 2015, arXiv 1308.1342 (38 min 11 s with a realistic Earth, over 17,000 mph at the center).
Fart: Hackensack Meridian Health, Live Science (some gas is absorbed into the blood and breathed out; expert
commentary, not a controlled study). Earth stops: Smithsonian "How Things Fly", Astronomy.com (about 1,037 mph at the
equator, zero at the poles).

Fall: Wikipedia and RAF Museum on Nicholas Alkemade (18,000 ft, pines and snow, sprained leg, 1944); terminal velocity
about 120 mph (12 s is approximate). Black hole: arXiv 2502.09734 (injury needs roughly 1.4e17 g; an encounter is
extremely unlikely), Scientific American. Ocean: NOAA (average depth 12,080 ft; about half of Earth's oxygen production,
most of it used up again by sea life); three million shipwrecks is a UNESCO estimate, not checked at the source here.
Cube: Science ABC, Gizmodo. Whale: NOAA Fisheries (up to 110 ft and 330,000 lb), Wikipedia "Exploding whale"
(a sperm whale, Tainan, January 2004); 25 elephants is our own arithmetic.

`what-if-26-dec-captions.md` holds the titles, captions, hashtags and pinned comments for these five.
