# Ex-Voco — tests

*Summary as of 2026-12-27.*

## The rule

Before a step is declared ready: two runs, in two environments (Chromium and Firefox, desktop and phone sizes), with
Playwright; no errors in the console; results written down in the log; whatever is left to check by eye or ear is
reported to Zoé.

## Tour Jean-sans-Peur version

| Script | What it checks |
|---|---|
| `tester_tour.py` | French home page, "Coming soon" portraits that do not open, "How it works", the three questions of each finished portrait (sound, animated face, interruption, end), English, link preview, microphone never requested, no console error or missing file |
| `tester_pocket_tts.py` | Pocket TTS starts with the pinned versions |

Last online runs (2026-12-27, Chromium and Firefox, desktop and phone sizes): `tester_tour.py` on the tower Space and
`tester_en_ligne.py` on the first version's Space, no failure in either. `tester_tour.py` cannot test the local copy
at the moment (see `bugs_and_fixes.md`).

Not checked yet: John the Fearless on a real phone, and the link preview in a messaging app.

The scripts below test the first version; those that open the page do not match this branch's page any more.

## Automated page tests (`outils/tests/`)

| Script | What it checks |
|---|---|
| `tester_site.py` | The page loads (3D scene ready), no console errors; one screenshot per case |
| `tester_navigation.py` | You cannot leave the viewing area around the bust (±45°, 0.8 to 2.5 m), dragging hard or with the wheel |
| `tester_video.py` | The bust's recorded answers: the video plays, another question interrupts the first one, switch to English, playback to the end |
| `tester_tableau.py` | Painting view with a fake relay: animated face square in place (error < 1.5 px), painting never under the buttons, short caption, face animated when the work speaks and hidden in silence, greetings, each painting sends the right work name to the relay, fallback when the relay is missing |
| `tester_direct.py` | Real conversation with Unmute (microphone simulated with a sound file): connection, first answer, animated face, still face in silence, interruption (Chromium), stop, fallback |
| `tester_reponses.py` | Visitor without a key, on a non-local address: the microphone is never requested, "reserved for invited guests" message, 4 answers for the bust, 2 per painting; each answer video exists, plays with sound and the "animated by AURA" caption, another question interrupts it, everything hides at the end; questions in English |
| `tester_acces.py` | Relay rules: no key and wrong key refused, 2 conversations accepted, the 3rd gets "busy", a freed slot is taken again. Currently broken (2026-12-11): run on the server, the relay closes a keyless connection before the test sends its first message; from Zoé's PC, Python crashes on TLS (antivirus HTTPS inspection, probably) |
| `tester_en_ligne.py` | The online site: 3D bust, a painting, no missing file, no console error; without a key, the fallback; with the key, the conversation starts |
| `tester_comparer.py` | Comparison page of AURA on paintings (trial phase) |

## Content tests (what the works say)

- **Trick questions** (`outils/llm/questions_pieges.py`): series per work, three answers per question, on the live
  model (Mistral Small 3.2). "Trick" series (dates, authors, inventions, medical questions), "off-topic" (shared by all
  works) and "period". Every mistake found (invented date, hypothesis stated as fact, Roman numerals) led to an
  instruction fix, then a new series. Results in `essais/llm/` (local).
- **Simulated dialogues with Unmute** (`outils/direct/dialogue_unmute.py`): a visitor played by another voice,
  conversation recorded in stereo. Measured: answer 0.1 to 1 s after the end of the question; the work goes quiet
  0.56 s (fr) and 0.66 s (en) after being interrupted; switching from French to English works.

- **Two conversations at once** (2026-12-11): two copies of the relay test script (`tester_relais.py`, on the
  server) run together, one with Charles VII and one with the bust: a question, then a second one that interrupts the
  answer. Both works answered (about 9.5 s of voice each, about 2 s after the question) and both interruptions
  worked.
- **English answers** (2026-12-11): Zoé's question on the colours of Charles VII's portrait and the trick series in
  English, before and after the English instructions: stock disclaimers 6/6 before, 0/36 after; repeated
  self-introductions 3/6 before, 0/72 after.

## Measurements

- **AURA speed** on the L40S: 3.1 s of compute per second of video, 2.0 s with `--compile` (16 frames/s needed).
  On the PC (RTX 5080, bf16): 95 s for 11.2 s of video.
- **Voice pitch** (median Hz): to find the English voice closest to each French voice, and to prove Charles VII's
  high-pitched voice bug (253 Hz instead of 84).
- **Projection colour** (saturation) and **eye stability** (pixels per frame): for the washed-out face and jittering
  eyes bugs.
- **Face placement in the paintings**: offset between the animated square and its place in the image, in pixels.

## By eye and ear (Zoé)

Choice of voices, portraits and paintings; approval of texts (greetings, recorded answers, "what we see" for each
painting); conversations through the microphone; look of the projection and faces; tests on phones and on the online
site. Several bugs were found this way (high-pitched voice, "Charles seize", projection spilling over, caption covering
the questions, videos refused on the Space).

## What the tests do not cover

- Perceived quality of the voice and the face (by ear and eye).
- Speech recognition in a real room (echo, noise): the microphone is simulated with a file.
- Real phone browsers (Safari on iOS, Chrome on Android): Playwright only simulates the screen size.
- The site on the Space from Zoé's PC (domain blocked by Avast).
- More than two visitors at once with real browsers (the limit is checked with scripts only).
- `tester_tableau.py` failed once in three runs on Chromium desktop (2026-12-10), between the About checks and the
  English conversation step; not reproduced since.
