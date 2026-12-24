# Shorts made with the zach-d-films skill

| Folder | Question |
|---|---|
| `knight-vs-train` | Could a knight's armor stop a train? |
| `coin-vs-train` | Could one tiny coin derail a train? |
| `jump-in-train` | If you jump inside a moving train, where do you land? |
| `knight-get-up` | Could a knight in full armor get back up? |
| `knight-vs-lightning` | Would a knight's armor save you from lightning? |

Each folder is a full project: link the kit (`ln -s ../../.claude/kit/node_modules node_modules`), check stills
(`node render.mjs stills 1,5,9 out`), then `node render.mjs video silent.mp4 30`. `sfx-batch.py <coin|jump|getup|lightning>`
writes `audio/mix.wav` (voice, effects and music) for the last four. `knight-vs-train/README.md` has the full command list.

Sources for the facts: Met Museum "Arms and Armor: Common Misconceptions" (suit 20-25 kg, less than a firefighter's gear,
Boucicaut on the ladder), Snopes and Live Science (coins and trains), Physics StackExchange and the National Lightning
Safety Institute notes quoted there (armor is not a true Faraday cage).
