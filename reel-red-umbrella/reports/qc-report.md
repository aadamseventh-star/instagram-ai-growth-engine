# Quality report: "ആ ചുവന്ന കുട"

## Measured on the finished file
| Check | Result |
|---|---|
| Format | 1080×1920, 30 fps, H.264, AAC 48 kHz, 103.9 s, 3,117 frames |
| Frozen or black stretches (0.3 s / 0.1 s) | None detected |
| Loudness | −13.9 LUFS, true peak −1.9 dBFS, no clipping |
| Silence around the main revelation | About 1.3 s before "അവൾക്ക്… ഓർമ്മ പോലുമില്ല" |
| Subtitles | One frame of each of the 41 captions inspected: letters join correctly, two lines at most, inside the safe area |
| Voice words | Speech recognition matched the script apart from spelling variants |

The full-quality upload master is about 9.9 Mbps. The copies in `final/` are about 4 Mbps to stay within repository limits.

## Limits of this check
- The picture was reviewed as sampled frames (about 1.7 per second) and automatic tests, **not by playing it in real time**.
- The sound was **not heard**. It was checked by measurement and speech recognition only. Please listen once, on a phone, before posting.
- No native Malayalam speaker has reviewed the voice or wording.

## Problems found and fixed
Raindrops running over her face like tears in the opening; a closed umbrella crossing her face; a visible join on the friend's kurta; stray vowels in the first voice take; long static holds, broken up with closer cuts.

## Scores (out of 10)
Editorial judgement. Sound-related scores rest on measurements, not listening.

| Category | Score | Why |
|---|---|---|
| Opening hook | 8 | Clear question at once, strong red against blue; quieter than a shock opening |
| Emotional authenticity | 7.5 | Specific, restrained story; a synthetic voice holds it back |
| Animation | 6.5 | Consistent and painterly, but jointed 2D figures, stiff walks and simple hands |
| Character consistency | 8.5 | One rig, same mole, braid and earrings across ages |
| Pronunciation | 7 | Words recognised correctly; prosody unheard |
| Subtitles | 9 | Clean conjuncts, clear emphasis, readable size |
| Visual storytelling | 8.5 | The umbrella carries the plot; the word is never shown |
| Audio | 6.5 | Balanced on the meters; a synthesised score is simpler than live instruments |
| Pacing | 7.5 | Something develops every few seconds; the middle is still slow |
| Shareability | 8 | A line people can send to someone; no lecture |
| Ending | 8.5 | An action instead of advice |
| Replay | 8 | Last shot returns to the first image |

**Average: 7.8.** No reach or virality is promised.

## Against the reference
Stronger: expressive faces, colour as story, shorter, no logo, a looping end. Weaker: the reference has a proven audience response, a blunter hook, and possibly a more natural voice, which could not be compared by ear.

## Voice takes and openings
Take C was chosen on pitch measurements: it had the clearest drop toward the climax and lift at the end, which fits the story. Opening A (red umbrella) was chosen over B (tearful close-up) and C (whispering silhouettes); see `openings-compared.jpg`.

## Voice change (second round)
Four new voices were recorded on the same timing and checked by speech recognition. None were heard by the checker.

| Voice | Result |
|---|---|
| **svara-tts, Malayalam female (recommended)** | Clearest on the script; native Malayalam model, Apache-2.0 licence. Best of two takes per phrase, lowered 1.4 semitones. "വരാന്ത" is slightly off in both takes |
| Emma (multilingual) | Mostly clear; "കുട" often recognised as "കൂടെ". An American multilingual voice, so an accent is possible |
| Ava (multilingual) | Misheard on "വരാന്ത" and one "മഴയാണ്" |
| Meera (Piper) | Rejected: "ഓർമ്മ പോലുമില്ല" was not recognised |

Final mix with svara: −13.9 LUFS, true peak −1.9 dBFS, silence before the revelation kept (1.25 s).
Files: `final/voice-options/svara_subtitled.mp4`, `svara_clean.mp4`, `voiceover_svara.wav`.
