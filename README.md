# ex-voco — a talking reliquary bust

![The reliquary bust in the apse of the virtual chapel, its projected face speaking](docs/demo.gif)

A personal web test, that could be expanded as a full cultural mediation project. A fifteenth-century carved wooden reliquary bust stands in a dim
virtual chapel. Using Kyutai's AURA (and ideally Unmute for a full-scale project), an animated face is projection-mapped onto the reliquary, bringing it to life. 
This is **not** an official Kyutai project, and the Hunt Museum is not involved: it does not make the bust speak.

## What you see

- **The object:** *Reliquary Bust* (HCM 006), the Hunt Museum, Limerick. Carved and painted wood with a rock
  crystal set in the head, dated to the fifteenth century. 3D scan by the Hunt Museum, CC0.
- **The room:** the apse of the chapel of Santa Fe de Montfred (Catalonia), a photogrammetry scan by medieval.cat,
  CC BY 4.0, cropped, rescaled and retextured for the web.
- **The face:** a still portrait with restored colours, projected onto the scan. When the bust answers, a talking
  video of that portrait is projected instead. The visitor can walk around the bust within ±45°.
- **The answers:** four precomputed questions per language: who it is, where it comes from, what the crystal is for,
  and a headache question that shows how medical topics are handled (history only, always pointing to a doctor).

## What is generated, and by what

| Part | Model or tool |
|---|---|
| Talking face video, from one portrait and one audio file | [AURA](https://github.com/kyutai-labs/aura) (Kyutai), run locally |
| Voice | [Pocket TTS](https://github.com/kyutai-labs/pocket-tts) (Kyutai), voice from the CML-TTS dataset (CC BY 4.0) |
| First draft of the answers | Gemma 4 E4B, run locally through Ollama; then reviewed and edited by hand |
| Restored colours of the face | Qwen-Image-Edit-2511 (through ComfyUI), guided by depth and contour maps of the scan |
| Video stabilisation onto the carved face | MediaPipe Face Landmarker and OpenCV |

The colours and the face are a **hypothetical reconstruction**, not a record of the original paint. Every fact the
bust states comes from the museum's record of the object and other cited sources (`fiche/`). It separates what is
established from what is supposed, and says when nothing is known. It never gives medical advice.

## Run it locally

Full instructions, including the live conversation on a GPU machine: [`docs/TESTER.md`](docs/TESTER.md).

The page itself is static (precomputed videos, no server-side code); the live conversation needs a GPU server.

```sh
git clone https://github.com/MajesticLog/ex-voco.git
cd ex-voco
python -m http.server 8000
```

Then open <http://localhost:8000/site/>, choose the bust, and click **Talk**. Without the live server, four
recorded answers are offered instead. Drag to walk around the bust and scroll to move closer. `?langue=en` starts
in English.

## Repository layout

| Path | Content |
|---|---|
| `site/` | The page (three.js 0.170 from a CDN, no build step), the chapel model, the projected portrait and videos |
| `3D/reliquary_bust.glb` | The Hunt Museum scan |
| `fiche/`, `personnage/`, `contenu/` | Sourced record of the object, the character's instructions, the validated answers |
| `outils/` | Preparation scripts: chapel cropping and rebaking (Blender), portrait and projection, answer → voice → video pipeline, Playwright tests |
| `PLAN.md`, `PLAN_statues.md`, `TODO.md` | Plan and task list (in French) |

The working notes and scripts are in French.

## Status

- Done: the chapel, the bust, the projected face (rendered as projector light on the wood), precomputed answers
  in French and English, a live spoken conversation with [Unmute](https://github.com/kyutai-labs/unmute) (Kyutai)
  that can be interrupted, a home page and an "About" panel with credits and notices.
- Next: a live animated face (AURA in real time needs a faster GPU than the one used so far), more works.

## Credits and licences

See [`CREDITS.md`](CREDITS.md) for every asset, model and library, with its source and licence.
AURA's weights are licensed CC BY-NC 4.0 and its code under a non-commercial licence: this demo is non-commercial.
