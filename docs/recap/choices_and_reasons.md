# Ex-Voco — choices and reasons

*Summary as of 2026-12-08. The full dated table is in `PLAN.md` ("Décisions prises", in French).*

## No real-time AURA during conversation

- **What we measured** on the NVIDIA L40S (2026-12-05): with Kyutai's published code, 3.1 s of compute per second of
  video (about 5 frames/s); with `torch.compile`, 2.0 s (about 8 frames/s). Real time needs 16: a factor of 2 is
  missing.
- **What Kyutai says** (AURA README): about 16 frames/s with `--compile` on an H100, 20.7 frames/s with their optimised
  pipeline. An H100 is roughly 2.5 to 3 times faster than an L40S for this kind of compute: the measured gap is
  consistent.
- **Checked in the code**: computation already runs in reduced precision (bf16, `autocast`) by default; no hidden gain
  there. AURA is trained at a fixed size and frame rate (576p, 16 frames/s).
- **On top of that**, the same GPU runs speech recognition, the voice and Mistral (Mistral had to be stopped to
  measure AURA, for lack of memory).
- **Choice**: recorded answers and "Hello!" are animated by AURA in sync with their voice; in free conversation, the
  face plays precomputed AURA animations while the work speaks (driven by the voice's loudness). The page says so:
  "Recorded answers are animated by AURA, in sync with the voice. In live conversation, AURA would need an H100 GPU to
  keep up in real time; on the GPU used here, the face plays a loop, so the lips don't follow the words." A caption
  "Face animated by AURA" appears during the synced answers, so visitors see what the model really does.

## Unmute rather than MoshiRAG

MoshiRAG was tried on the same GPU (2026-12-05): it works, but with a single voice, in English only, and it was not
reliable enough to play the statue. Unmute allows one set of instructions per work, chosen voices, French and English,
and interruption; Zoé tested it with the microphone: "it works very well".

## The language model: Mistral Small 3.2

- Gemma 4 E4B was chosen first, locally (trick questions: no serious mistake, against 4 for Ministral 3 8B).
- For live use, on the L40S: Mistral Small 3.2 24B (Apache 2.0, open access), served by llama.cpp. vLLM was ruled out:
  a 38.5 GB Docker image that filled the disk, and not enough memory. The trick-question series were rerun on Mistral
  for each work.
- The topic is held by the instructions alone, measured with trick and off-topic question series; no extra filter,
  which would add latency to the conversation.

## What the works say

- **The work speaks as an object**, never in the name of the person depicted; anonymous sitters preferred.
- **Strict facts, free period**: facts about the work come from its record sheet (the museum record); the period in
  general can be told more freely. Before, the paintings refused to talk about their time.
- **Established / assumed / unknown**: "people think that…", "nobody knows who commissioned me".
- **Numbers written out** in the instructions ("Charles sept", "quinzième siècle"): the TTS misread Roman numerals
  ("Charles seize").
- **The work does not speak first**; it prompts again after 10 s of silence (reversible patch of Unmute): it used to
  talk over the visitor.
- **A short "Hello!"** on arrival (before: a self-introduction after 10 s): simpler, and it shows the synced face
  straight away.

## Mostaert withdrawn (2026-12-08)

Jan Mostaert's *Portrait of an African Man* is an important painting, but in conversation it kept getting stuck,
repeating that it is "the portrait of an African man". Having an AI speak for the portrait of an anonymous Black man
needs particular care (voice, accent, risk of stereotypes): withdrawn for now, to be discussed with Kyutai. Its files
are kept (`archives/mostaert/`).

## Voices

- Kyutai voices (kyutai/tts-voices), CC BY 4.0: French speakers from CML-TTS, chosen by ear by Zoé.
- In English, a British accent (VCTK) for the non-French works, chosen to be close in pitch to the French voice;
  Charles VII, King of France, keeps his French voice. Expresso and EARS were ruled out (non-commercial licences).

## The bust

- **Hunt Museum Reliquary Bust** (CC0, no NoAI notice); CC BY-NC-ND scans (no modification allowed) and NoAI scans are
  excluded by rule.
- **Humanised face dropped** ("uncanny valley" effect); a restored polychromy is kept, without the crystal.
- **Physical projection**: the video is projected onto the geometry, like a video projector, rather than pasted as a
  texture; visitors can move around the bust (±45°).
- **Mask**: the whole oval of the face (restored on 2026-12-08: better than the eyes-nose-mouth mask of 2026-12-07,
  which cut off the chin).
- **Setting**: the chapel of Santa Fe de Montfred (medieval.cat, CC BY 4.0); the Cluny scans carried a NoAI notice.

## The paintings

- AURA on the cropped face, then blended back into the whole painting: only the face moves (otherwise AURA crops the
  whole image and the face becomes too small).
- Ruled out after trials: the Mona Lisa and a Bronzino (AURA distorted the face).
- Short caption (painter, title, date); museums and credits in "About": space is tight on phones.

## Hosting

- **Machine**: the L40S lent by Kyutai until the interviews.
- **Tailscale Funnel** rather than opening ports: nothing to ask Kyutai, a stable https address, no open port on the
  machine.
- **Main link on ts.net**, Hugging Face Space as a static showcase: the `static.hf.space` domain is blocked by some
  antivirus software (Avast), and the page ran into browser security rules for videos served from another domain.
- **Access**: conversation needs a key in the link (one GPU); without a key, recorded answers straight away, without
  asking for the microphone. At most 2 simultaneous conversations.
- **Privacy**: visitors' sentences are not logged.

## Rights

- Painting images: public domain or CC0, except the Fayum man photo (Sailko, CC BY-SA 3.0): the cropped image and the
  videos derived from it are under the same licence, as stated in `CREDITS.md` and "About".
- AURA weights are CC BY-NC: non-commercial use.
- Disclaimer: "Historical content, partly generated by AI: it may contain errors." The former medical disclaimer
  (inherited from an early project on Hildegard of Bingen) was removed; the bust's answer to "I have a headache" points
  to a doctor.
