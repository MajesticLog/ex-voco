# ex-voco — works of art that talk back

https://github.com/user-attachments/assets/7d7a07b3-b0d5-4e81-bfcc-fc1fc025b302

*On a computer: Charles VII answers a recorded question, then a live conversation through the microphone (only the
work's voice was recorded, not the visitor's).*

A personal web test, that could be expanded as a full cultural mediation project. Works of art speak, and visitors
talk to them to learn their story. A fifteenth-century carved wooden reliquary bust stands in a dim virtual chapel,
with an animated face projection-mapped onto it; four painted portraits get an animated face on the painting itself.
The talking faces come from Kyutai's AURA, the live spoken conversation from Kyutai's Unmute.
This is **not** an official Kyutai project, and no museum is involved: none of them makes these works speak.

https://github.com/user-attachments/assets/b0dc2289-5f54-49df-9956-22d32081c516

*On a phone: the home carousel, a recorded answer from the Fayum portrait of a woman, then a live conversation.*

![The reliquary bust in the apse of the virtual chapel, its projected face speaking](docs/demo.gif)

## What you see

- **The object:** *Reliquary Bust* (HCM 006), the Hunt Museum, Limerick. Carved and painted wood with a rock
  crystal set in the head, dated to the fifteenth century. 3D scan by the Hunt Museum, CC0.
- **The room:** the apse of the chapel of Santa Fe de Montfred (Catalonia), a photogrammetry scan by medieval.cat,
  CC BY 4.0, cropped, rescaled and retextured for the web.
- **The face:** a still portrait with restored colours, projected onto the scan. When the bust answers, a talking
  video of that portrait is projected instead. The visitor can walk around the bust within ±45°.
- **The paintings:** Jean Fouquet, *Charles VII* (Louvre); Pisanello, *Portrait of a Princess of the House of
  Este* (Louvre); two Fayum mummy portraits, a man (Brooklyn Museum) and a woman in a blue mantle (Metropolitan
  Museum of Art). Only the face moves: AURA animates a crop of the face, which is then blended back into the whole
  painting. (Jan Jansz Mostaert's *Portrait of an African Man* was withdrawn on 2026-12-08; its files are kept in
  `archives/mostaert/`.)
- **Lip sync:** recorded answers are animated by AURA, in sync with the voice. In live conversation, AURA would need
  an H100 GPU to keep up in real time; on the GPU used here, the face plays a loop, so the lips don't follow the words.
- **The conversation:** each work speaks as an object, never as the person depicted. It answers in the visitor's
  language, sticks to its record for facts about itself, and may talk more freely about its period in general.
- **Recorded answers:** shown first under each work, before **Talk**: four per language for the bust (who it is,
  where it comes from, what the crystal is for, and a headache question that shows how medical topics are handled:
  history only, always pointing to a doctor), two per painting (who it is, how it was made).
- **Languages:** English by default, French with `?langue=fr`. Each work has its own instructions in both languages
  (`personnage/`, `personnage/en/`). In English, the non-French works speak with a British voice; Charles VII keeps
  his French voice.
- **About:** an overlay whose arrows point from each Kyutai model to what it does: AURA to the face, Pocket TTS to
  the mouth, Unmute to the **Talk** button.

## What is generated, and by what

| Part | Model or tool |
|---|---|
| Talking face video, from one portrait and one audio file | [AURA](https://github.com/kyutai-labs/aura) (Kyutai), run locally |
| Live conversation (speech recognition, voice, interruptions) | [Unmute](https://github.com/kyutai-labs/unmute) (Kyutai), with Mistral Small 3.2 as the language model (not a Kyutai model) |
| Voice of the recorded videos | [Pocket TTS](https://github.com/kyutai-labs/pocket-tts) (Kyutai), voices from the CML-TTS and VCTK datasets (CC BY 4.0) |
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

Then open <http://localhost:8000/site/> and choose a work. Click one of the recorded questions, or **Talk** for the
live conversation (without the live server, the recorded questions stay available). Drag to walk around the bust
and scroll to move closer. `?langue=fr` starts in French.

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
  in French and English, four talking paintings, a live spoken conversation with
  [Unmute](https://github.com/kyutai-labs/unmute) (Kyutai) that can be interrupted, a home page with a carousel
  and an "About" overlay whose arrows show what each Kyutai model does (face, voice, conversation), with a link to the credits.
- Online: <https://potiron-ex-voco.static.hf.space>
  ([Hugging Face Space](https://huggingface.co/spaces/Potiron/ex-voco)), with the recorded answers. The live
  conversation ran on an NVIDIA L40S lent by Kyutai; that server is no longer reachable (checked on 2026-12-27). To try
  the conversation, run it on your own GPU machine: [`docs/TESTER.md`](docs/TESTER.md).
- Known limits: at most two live conversations at a time (a third visitor gets the recorded answers and can try
  again later); an open conversation has no time limit yet, so an idle tab keeps its place; in live conversation
  the lips do not follow the words (see above).
- Next: this version is kept as it is. Work continues on the
  [`tour-jean-sans-peur` branch](https://github.com/MajesticLog/ex-voco/tree/tour-jean-sans-peur): a static version with
  portraits around John the Fearless, proposed to the Tour Jean-sans-Peur in Paris (not an official project of the tower).

## Credits and licences

See [`CREDITS.md`](CREDITS.md) for every asset, model and library, with its source and licence.
AURA's weights are licensed CC BY-NC 4.0 and its code under a non-commercial licence: this demo is non-commercial.
