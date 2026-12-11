# Testing Ex-Voco on your own

Two ways to try the demo. The first needs nothing but a computer; the second adds the live spoken conversation
and needs a machine with an NVIDIA GPU.

## 1. Without a GPU: recorded answers (5 minutes)

You need Python 3 and a recent Chrome, Edge or Firefox. Headphones are better.

```sh
git clone https://github.com/MajesticLog/ex-voco.git
cd ex-voco                      # start the server from the repository root, not from site/
python -m http.server 8000
```

Open <http://localhost:8000/site/>.

1. The home page shows the works in a carousel: the reliquary bust (3D, projection mapping) and four painted
   portraits (Fouquet's Charles VII, Pisanello's princess, a man and a woman from the Fayum).
   Use the arrows or click a neighbour to bring it to the centre, then click the centre one to open it.
2. In the chapel, drag to walk around the bust (±45°) and scroll to move closer.
3. Under each work, recorded questions are shown first (four for the bust, two per painting), then "or" and
   **Talk**. Click a question to hear the answer and see the face speak (precomputed AURA video, in sync with the
   voice). The first **Talk** plays a short recorded "Hello!", then opens the live conversation; without the live
   server, the page says the conversation is unavailable and keeps the recorded questions.
4. **FR / EN** (top right) switches the language (English by default; `?langue=fr` starts in French). In English,
   the non-French works speak with a British voice; Charles VII keeps his French voice. **About** shows an overlay
   whose arrows point from each Kyutai model to what it does (AURA: the face, Pocket TTS: the mouth, Unmute:
   **Talk**), with a link to the credits.

If you see "Error code: 404 — File not found", the server was started from the wrong folder: stop it (Ctrl+C),
`cd` to the repository root and start it again.

## 2. With a GPU: live conversation

The bust listens through the microphone and answers aloud; you can interrupt it. This uses
[Unmute](https://github.com/kyutai-labs/unmute) (Kyutai speech-to-text and text-to-speech) with a language model
(Mistral Small 3.2, not a Kyutai model), and a small relay that converts audio between the page and Unmute.
Recorded answers are animated by AURA, in sync with the voice. In live conversation, AURA would need an H100 GPU
to keep up in real time; on the GPU used here, the face plays a loop, so the lips don't follow the words.

### What you need

- A Linux machine with an NVIDIA GPU: about 27 GB of GPU memory in use (measured on an L40S, 46 GB).
  About 40 GB of free disk (Docker images, a 16 GB language model, speech models).
- Docker with the NVIDIA Container Toolkit, Python 3 with PyYAML, `git`, and [`uv`](https://docs.astral.sh/uv/).
- No Hugging Face token is required. If anonymous downloads are rate-limited, put a token in a `.env` file
  next to `docker-compose.yml` (`HUGGING_FACE_HUB_TOKEN=...`), never in the code.

### On the GPU machine

The paths below assume the folder `/root/statues`, which the relay uses by default.

```sh
mkdir -p /root/statues && cd /root/statues
git clone https://github.com/MajesticLog/ex-voco.git
git clone https://github.com/kyutai-labs/unmute.git
cd unmute && git checkout c49982e && cd ..        # version tested; a later change broke the build

# Project additions (Kyutai's files are not modified, except one patch below)
mkdir -p ajouts voix modeles
cp ex-voco/outils/direct/serveur/start_moshi_server_public.sh ex-voco/outils/direct/serveur/tts.toml ajouts/
cp ex-voco/outils/direct/serveur/docker-compose.override.yml ex-voco/outils/direct/serveur/voices.yaml unmute/
cp ex-voco/personnage/instructions.md ex-voco/personnage/instructions.en.md .
# Paintings' instructions, French and English (the relay picks instructions and voice by the work's name and the
# page's language, from a fixed list in relais.py)
# Note: the TTS only knows the voices present when it started; after adding a voice, run
# `docker compose restart tts` (an unknown voice silently falls back to the default voice).
mkdir -p consignes && cp ex-voco/personnage/consignes/*.md consignes/

# Language model (Apache 2.0, about 16 GB)
uvx hf download unsloth/Mistral-Small-3.2-24B-Instruct-2506-GGUF \
    Mistral-Small-3.2-24B-Instruct-2506-Q5_K_M.gguf --local-dir modeles

# Voices (kyutai/tts-voices, CC BY 4.0): one French and one English voice per work (list in relais.py),
# and Unmute's default voice
for v in cml-tts/fr/1406_1028_000009-0003 cml-tts/fr/4193_3103_000004-0001 \
         cml-tts/fr/12205_11650_000004-0002 cml-tts/fr/4482_3103_000063-0001 cml-tts/fr/7591_6742_000149-0002; do
  uvx hf download kyutai/tts-voices --local-dir voix "${v}_enhanced.wav" "${v}_enhanced.wav.1e68beda@240.safetensors"
done
for v in vctk/p227_023 vctk/p229_023 vctk/p231_023 vctk/p243_023; do
  uvx hf download kyutai/tts-voices --local-dir voix "${v}.wav" "${v}.wav.1e68beda@240.safetensors"
done
uvx hf download kyutai/tts-voices --local-dir voix unmute-prod-website/default_voice.wav \
    "unmute-prod-website/default_voice.wav.1e68beda@240.safetensors"

# Add the "statue" character type to Unmute, copy the character into voices.yaml, start everything
cd unmute
python3 ../ex-voco/outils/direct/patch_unmute_statue.py
mkdir -p unmute && cp ../ex-voco/outils/direct/maj_personnage.py ../ex-voco/outils/direct/scenarios.json unmute/
python3 unmute/maj_personnage.py
docker compose up -d --build
```

Optional, but closer to the demo: by default Unmute's bot speaks first and nudges the visitor after 7 s of silence.
`outils/direct/serveur/patch_handler.py` makes the work wait for the visitor and nudge only after 10 s; see
`outils/direct/serveur/LISEZMOI.md` (in French) for the commands and how to undo it.

The first start is long (images, model downloads, and the speech server is compiled): count 20 to 40 minutes.
It is ready when `curl -s localhost/api/v1/health` answers. Unmute only listens on the machine itself
(127.0.0.1); nothing is exposed to the network.

Then start the relay (it also listens on 127.0.0.1 only):

```sh
cd /root/statues/ex-voco/outils/direct
nohup uv run --with "sphn==0.2.*" --with websockets --with numpy python relais.py > relais.log 2>&1 &
```

### On your computer

1. Open an SSH tunnel to the relay and leave it running:
   `ssh -N -L 8765:localhost:8765 user@gpu-machine`
2. Serve the page from the repository root: `python -m http.server 8000`
3. Open <http://localhost:8000/site/>, open the bust or a painting, then **Talk**, and allow the microphone.
   Use headphones: the browser cancels echo, but the bust may still hear itself through speakers.
4. Speak in French or English (choose the language with **FR / EN** before clicking **Talk**).
   The words the work understood are shown on screen; speak over it to interrupt; **Stop** ends the conversation.

The microphone only works on `localhost` or over HTTPS: do not open the page through the computer's IP address.
To use a relay at another address, add `?relais=ws://host:port` (or `wss://` if the page is served over HTTPS).

### If something does not work

| What you see | Likely cause |
|---|---|
| "Conversation unavailable for now. Here are some recorded answers." | The tunnel or the relay is not running, or Unmute is still starting. Check `relais.log` and `curl localhost/api/v1/health` on the GPU machine. |
| "microphone refused" | The browser blocked the microphone: allow it in the address bar, and open the page on `localhost`. |
| The bust answers in the wrong language, or mishears | Speech recognition errors; speak a little closer to the microphone. The character's instructions are in `personnage/instructions.md` and `personnage/instructions.en.md` (copy them again; the relay rereads them at each conversation). |
| "The works are already talking with other visitors" | Two conversations are already open (the relay allows two at a time, `MAX_CONVERSATIONS`). Wait for one to end, then click **Talk** again. |

### Automated test

`outils/tests/tester_direct.py` runs the whole path in Chromium and Firefox (home page, connection, greeting,
an answer, an interruption, the fallback): see the comment at the top of the file.

## Licences

Non-commercial use only (AURA weights are CC BY-NC 4.0). Every asset, model and library is listed in
[`CREDITS.md`](../CREDITS.md). This is a personal project, not an official Kyutai demo.
