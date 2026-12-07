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

1. The home page lists the works. Click **the reliquary bust** (the other works are placeholders, "coming soon").
2. In the chapel, drag to walk around the bust (±45°) and scroll to move closer.
3. Click **Talk**. Without the live server, the page says the conversation is unavailable and shows four
   recorded answers instead: click one to hear it and see the projected face speak (precomputed AURA video).
4. **FR / EN** (top right) switches the language; **About** has the object record, what is reconstructed,
   the Kyutai models and the credits.

If you see "Error code: 404 — File not found", the server was started from the wrong folder: stop it (Ctrl+C),
`cd` to the repository root and start it again.

## 2. With a GPU: live conversation

The bust listens through the microphone and answers aloud; you can interrupt it. This uses
[Unmute](https://github.com/kyutai-labs/unmute) (Kyutai speech-to-text and text-to-speech) with a language model
(Mistral Small 3.2, not a Kyutai model), and a small relay that converts audio between the page and Unmute.
The face is not animated live (AURA is too slow on this GPU): muted precomputed AURA videos play while the
voice is loud enough, so the lips do not follow the exact words.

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
cp ex-voco/personnage/instructions.md instructions.md
# Paintings' instructions (the relay picks them by the work's name; voice 4193 is the portrait of Charles VII's)
# Note: the TTS only knows the voices present when it started; after adding a voice, run
# `docker compose restart tts` (an unknown voice silently falls back to the default voice).
mkdir -p consignes && cp ex-voco/personnage/consignes/charles7.md consignes/

# Language model (Apache 2.0, about 16 GB)
uvx hf download unsloth/Mistral-Small-3.2-24B-Instruct-2506-GGUF \
    Mistral-Small-3.2-24B-Instruct-2506-Q5_K_M.gguf --local-dir modeles

# Voices (kyutai/tts-voices, CC BY 4.0): the bust's voice and Unmute's default voice
uvx hf download kyutai/tts-voices --local-dir voix \
    cml-tts/fr/1406_1028_000009-0003_enhanced.wav \
    "cml-tts/fr/1406_1028_000009-0003_enhanced.wav.1e68beda@240.safetensors" \
    unmute-prod-website/default_voice.wav \
    "unmute-prod-website/default_voice.wav.1e68beda@240.safetensors"     cml-tts/fr/4193_3103_000004-0001_enhanced.wav     "cml-tts/fr/4193_3103_000004-0001_enhanced.wav.1e68beda@240.safetensors"

# Add the "statue" character type to Unmute, copy the character into voices.yaml, start everything
cd unmute
python3 ../ex-voco/outils/direct/patch_unmute_statue.py
mkdir -p unmute && cp ../ex-voco/outils/direct/maj_personnage.py ../ex-voco/outils/direct/scenarios.json unmute/
python3 unmute/maj_personnage.py
docker compose up -d --build
```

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
3. Open <http://localhost:8000/site/>, click the bust (or the portrait of Charles VII), then **Talk**, and allow the microphone.
   Use headphones: the browser cancels echo, but the bust may still hear itself through speakers.
4. Speak in French or English (choose the language with **FR / EN** before clicking **Talk**). "The work is
   listening…" / "The work is speaking…" shows the state; speak over it to interrupt; **Stop** ends the conversation.

The microphone only works on `localhost` or over HTTPS: do not open the page through the computer's IP address.
To use a relay at another address, add `?relais=ws://host:port` (or `wss://` if the page is served over HTTPS).

### If something does not work

| What you see | Likely cause |
|---|---|
| "Conversation unavailable for now. Here are some recorded answers." | The tunnel or the relay is not running, or Unmute is still starting. Check `relais.log` and `curl localhost/api/v1/health` on the GPU machine. |
| "microphone refused" | The browser blocked the microphone: allow it in the address bar, and open the page on `localhost`. |
| The bust answers in the wrong language, or mishears | Speech recognition errors; speak a little closer to the microphone. The character's instructions are in `personnage/instructions.md` (copy again and rerun `maj_personnage.py`, then `docker compose restart backend`). |

### Automated test

`outils/tests/tester_direct.py` runs the whole path in Chromium and Firefox (home page, connection, greeting,
an answer, an interruption, the fallback): see the comment at the top of the file.

## Licences

Non-commercial use only (AURA weights are CC BY-NC 4.0). Every asset, model and library is listed in
[`CREDITS.md`](../CREDITS.md). This is a personal project, not an official Kyutai demo.
