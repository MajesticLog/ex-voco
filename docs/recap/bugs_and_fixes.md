# Ex-Voco — bugs and fixes

*Summary as of 2026-12-27. For each bug: what we saw, the cause, the fix.*

Method: reproduce, describe, explain the cause, propose a plan, wait for Zoé's approval, fix, rerun the tests in two
browsers.

## Tour Jean-sans-Peur version

| Symptom | Cause | Fix |
|---|---|---|
| Recorded answers never ended (2026-12-22) | The video kept the `loop` attribute, useful only in live conversation | Attribute removed |
| On phones, "How it works" touched the title (2026-12-22) | Not enough margin | Margin added |
| Pocket TTS no longer started (2026-12-22) | Incompatible versions of its dependencies | `pocket-tts` 4.0.1 pinned with `tokenizers` 0.23.3, and a test (`tester_pocket_tts.py`); to be carried over to `main` |
| Production stopped by the system (2026-12-23) | Not enough memory: AURA takes about 23 GB of RAM while loading | Large programs closed before a run |
| `tester_tour.py` stopped with a NameError without an address (found 2026-12-27) | A search and replace had also changed the line defining `PAGE` | `PAGE` points to the local copy again; checked locally and online |

Known, not fixed yet:

- **A truncated voice is reused** (2026-12-23): if production stops during Pocket TTS, `produire_visages.py` keeps the
  incomplete `voix.wav`, and the next run makes a one-frame video. Workaround: delete the folder. Planned: write to a
  temporary file, then rename it.

## The bust and its projection

| Symptom | Cause | Fix |
|---|---|---|
| Pale, washed-out face during the video (saturation 28 vs 62) | three.js did not convert the video texture from sRGB to linear | Textures read raw and converted in the shader (saturation 69–70 vs 68–69) |
| Black shadow on the nose | The projection faded too much on surfaces seen at a grazing angle by the "projector" | Fade only where the beam grazes; minimum attenuation 65% |
| Jittering eyes | Stabilisation relied on landmarks that jitter by about 1 px | Fine alignment (ECC) on forehead, temples and nose, local eye registration; video raised to 32 frames/s |
| The projection tinted the skullcap and the robe | A 25% spill outside the mask, multiplied by the ×4 light gain | Spill set to 0; eyes-nose-mouth mask (2026-12-07), then back to the face oval (2026-12-08, better result, chin included) |
| "I can still see the ears" after the fix | The browser served the old mask image from cache | File renamed |
| On the Space: dark, misplaced face with no mask, no animation during an answer (the voice plays) | The Space serves videos from another domain; without `crossOrigin`, the browser refuses to use them as a 3D texture ("SecurityError… cross-origin data", seen in Zoé's console) | `video.crossOrigin = "anonymous"`; the main link serves everything from the same machine |
| On phones, "Drag to move around the bust" hidden under the buttons | Hint placed at the height of the top buttons | Moved below the buttons on narrow screens |

## The paintings

| Symptom | Cause | Fix |
|---|---|---|
| Mona Lisa: two mouths visible | Leonardo's lip line, kept as "fine texture", stayed above AURA's mouth | "Video only" zones around lips and eyes; then the Mona Lisa was dropped (AURA distorted the whole face) |
| Pisanello: blending impossible | The face detector does not find a profile | Crop, placement and mask made by hand (Krita) |
| The caption covered the questions and the transcript (mostly on phones, Fayum man) | Space under the painting fixed in pixels, sized for the "Talk" button only; three-line caption | Space measured from the real height of the bottom of the screen; caption cut to painter, title, date |
| "The work is listening / speaking" slipped under the caption | Overlap | Messages removed (not needed) |
| The "About" panel stayed open after going back to the home screen (2026-12-09) | Only its own button closed it; changing screens did not | Closed on every screen change; checked in the paintings test |

## Live conversation

| Symptom | Cause | Fix |
|---|---|---|
| "Who made you?" -> "I was made by Kyutai" | Unmute wraps every prompt in fixed text about its own website | "Statue" prompt type; mention of Kyutai reworded (voice and ears) |
| Charles VII's voice high-pitched and childlike (253 Hz instead of 84) | State of the voice server after adding voices (an unknown voice silently falls back to the default) | Restart of the voice service (82 Hz measured afterwards) |
| "Charles seize" | The language model writes "Charles VII" in Roman numerals, misread by the TTS | Numbers written out in the instructions |
| The paintings refused to talk about their period | Instructions locked too tight against inventions | Strict facts about the work, free period |
| The work talked over the visitor when the conversation opened | Unmute makes the bot speak as soon as it connects | Patch: it waits for the visitor, prompts again after 10 s of silence |
| Subtitles without spaces | Unmute sends text word by word | Spaces restored |
| "Conversation unavailable" during tests | SSH tunnels dropped (sleep, network) | Keep-alive tunnels; then hosting without a tunnel (Tailscale Funnel) |
| With two visitors, the 2nd conversation was cut at once ("Too many people are connected to service 'stt'") | Unmute's speech recognition set to a single slot | Raised to 2 slots (+0.1 GB of GPU memory); the relay cleanly refuses a 3rd ("The works are already talking with other visitors") |
| On a server error the page showed Unmute's raw text ("Internal server error :( Complain to Kyutai") (2026-12-09) | The relay passed Unmute's error message through | The relay logs it and sends a bare error; the page shows its own translated message ("something went wrong, please try again in a moment") |
| In English the works kept ending with "I'm just a painting, I can't say for sure", and some introduced themselves again; French answers were fine (2026-12-11) | The prompts were all in French: in English the model translated the caution rules on the fly into a stock disclaimer; the Unmute template still asked for a greeting, now a recorded video | English prompts (`personnage/en/`, `OEUVRE.en.md`) chosen by the relay for English pages; English Unmute template without the greeting section |

## Production and tools

| Symptom | Cause | Fix |
|---|---|---|
| Downloads refused (certificate) | HTTPS inspection by the PC's antivirus | `--system-certs` for uv |
| Transfer of the scan cut intermittently (local Python server) | Not established (lead: the antivirus) | Files served by Playwright in the tests |
| Page never ready ("Invalid or unexpected token") | Shader strings broken by real line breaks | JavaScript template literals |
| Production script invalid for a few minutes (2026-12-08) | An automatic replacement put real line breaks in a regular expression, while a running production was relaunching that script | Fixed at once, no video affected; rule: never edit a script that a running production relaunches |
| Production stopped halfway | DNS outage during speech synthesis | Missing step rerun (finished steps are skipped) |

## Unresolved or to be clarified

- **Portraits sometimes stop animating on mobile** (reported 2026-12-08): not reproduced; needs details (link, phone,
  conversation or recorded answer). Lead for conversation: a mobile browser may refuse to restart the video after a
  pause.
- **"Does not understand"** at times in live mode: echo or room noise assumed, not verified; to try with a headset.
- **A slight jump** of one frame in the bust video, at a junction between AURA blocks (frame 141).
- **An idle conversation keeps its place** (seen 2026-12-11): the relay has no time limit, so a visitor who leaves a
  conversation open in a tab blocks one of the two places. Planned: end a conversation after a silence or a
  maximum duration.
- **`tester_acces.py` no longer runs** (2026-12-11): see `tests.md`.
- **English answers, remaining flaws**: Pisanello sometimes speaks as the sitter ("I'm just a young woman…") or says
  "they used mirrors"; Charles VII says "my garment".
