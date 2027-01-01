# കാമുകൻ (Kaamukan / "The Lover")
Original 62 s Malayalam animated Reel, 1080x1920, 24 fps. Fictional story.

"My grandmother has a lover at seventy-two." Every evening at six he comes with jasmine, asks if he may sit, and she blushes as if they had never met. Then the film rewinds to show where he comes from: their own back door. He is her husband. Dementia erased him, so he courts her again every day.

## Why the script is built this way
Public reels found by Malayalam searches, view counts as shown when checked (1 Jan 2027). They are references for subject and tone only; nothing was copied.

| Seen in popular Malayalam reels | Choice here |
|---|---|
| Grandmother bond: [My Oma](https://www.instagram.com/reel/DYACwjei4Zf/), about 1.9 M views | A grandmother at the centre, told by her grandchild |
| Tender love stories in the same searches, roughly 0.5 to 1.2 M | Old-age romance |
| AI animation in Malayalam can travel: a comedy at about 1.2 M | Animated, but painterly |

| Evidence | Choice here |
|---|---|
| Being moved raises the wish to share ([study](https://www.tandfonline.com/doi/full/10.1080/15213269.2019.1601569)) | Love that is promised again daily, not only loss |
| Later reversals surprise more ([study](https://doi.org/10.1037/ppm0000711)) | The husband is revealed at 0:34, after more than half the film |
| Characters, warmth and surprise go with more sharing of video ads ([study](https://journals.sagepub.com/doi/10.1177/0022242919841034)) | Two faces, few words, one twist |

Made for a second viewing: her wedding ring is in the very first shot, the picture itself rewinds, and the last scene leads back into the first. Not all studies agree (one trial found no effect of emotional content on forwarding), and none of this predicts views.

Inspiration from life, not a retelling: [a husband with Alzheimer's who proposed to his wife again](https://www.cbsnews.com/news/steve-hartman-lisa-peter-marshall-alzheimers-disease-wedding).

## How it was made
- Opening scenes: Canva AI video. Other scenes: painted with FLUX.2 klein 4B, animated with Wan2.2 TI2V 5B Turbo, decoded with taew2_2, all run locally for free. `project/gen` holds the prompts; the model weights are not included.
- Voices: native Malayalam ElevenLabs voices through vidIQ (Samitha, Manikandan, Sunaina). AI voices, 5 free credits.
- Music and sounds: written in `project/score.py`, no samples.
- Checks: 1483/1483 frames, no black or frozen sections, -14.0 LUFS, peak -1.8 dBFS. Malayalam speech recognition returned all 14 lines matching the script (spelling and spacing aside). Not heard by a person yet.
- Instagram asks for an AI label on realistic AI-made content; adding it is recommended.
