# Real-time mouth animation: exploration plan

Approved by Zoé on 2026-12-26. Time limit: **2 h** in total, then a written decision (keep, shelve, or extend with a new limit).

Goal: find a model other than AURA that can animate the mouth of a painted portrait live, from speech audio.
"Done" means: one model meets the four criteria below, or a written note explains why none does.

## Acceptance criteria (set before testing)

1. At least 25 frames per second, sustained over a 20 s answer.
2. Less than 0.5 s between the audio going in and the matching image coming out.
3. Faithful to the painting: identity, brushwork and colours kept outside the mouth area; judged by Zoé, side by side with AURA.
4. Licences (code, weights, dependencies) compatible with free use at the Tour Jean-sans-Peur.

## Candidates (project pages read on 2026-12-26)

| Model | For | To check |
|---|---|---|
| [MuseTalk 1.5](https://github.com/TMElyralab/MuseTalk) | MIT code; authors state 30 fps+ on a Tesla V100; accepts a still image | 256 x 256 face area; jitter and lip details listed as known limits; commercial use "needs to be confirmed with HDTF" (training data) |
| [Ditto](https://github.com/antgroup/ditto-talkinghead) | Apache 2.0 code; starts from one image; has a `stream_pipeline_online.py` file | speed and memory not stated in the README; licence of the weights and of the InsightFace detector |

Neither README documents live audio input. LivePortrait is left out: it is driven by a video, not by audio.

## Steps

1. **Licences and live audio (20 min).** Read licence files and streaming code. Drop what cannot be used at the tower.
2. **Test on Zoé's PC (1 h 10).** RTX 5080 Laptop, 16 GB. John the Fearless, same audio as an existing AURA answer.
   Ask Zoé before any installation; separate environment, nothing added to this project. Measure fps, delay and memory.
3. **Comparison and decision (30 min).** Side-by-side videos with AURA, then the decision in `CARNET.md` and `TODO.md`.

At most two models. Three rejected attempts on one model: stop and move on.
Renting a graphics card comes later, only if a model passes, and with Zoé's agreement on the cost.
