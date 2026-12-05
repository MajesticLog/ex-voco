#!/bin/bash
# Lance le test MoshiRAG sur la L40S (une seule carte) : LLM de recherche Qwen3-4B (llama.cpp, port 8002),
# conditionneur en bf16 (port 8001), puis inférence sur les fichiers de moshirag-test/in,
# ou, avec l'argument « direct », le serveur web (port 8998, local : tunnel SSH -L 8998:localhost:8998).
# Unmute est arrêté pendant le test (mémoire de la carte) ; relancer ensuite : moshirag_arreter.sh
set -e
cd ~/statues
M=modeles/Qwen3-4B-Instruct-2507-Q8_0.gguf
[ -f $M ] || curl -sL -o $M https://huggingface.co/unsloth/Qwen3-4B-Instruct-2507-GGUF/resolve/main/Qwen3-4B-Instruct-2507-Q8_0.gguf

(cd unmute && docker compose stop llm stt tts backend 2>/dev/null)
docker rm -f recherche-qwen >/dev/null 2>&1 || true
docker run -d --name recherche-qwen --gpus all -p 127.0.0.1:8002:8000 -v ~/statues/modeles:/modeles \
  ghcr.io/ggml-org/llama.cpp:server-cuda -m /modeles/Qwen3-4B-Instruct-2507-Q8_0.gguf \
  --alias qwen3-4b --host 0.0.0.0 --port 8000 -ngl 99 -c 16384 --jinja >/dev/null
for i in $(seq 1 30); do curl -s localhost:8002/v1/models | grep -q qwen && break; sleep 2; done

. ~/statues/moshirag-test/env.sh
export LLM_MODEL_NAME=qwen3-4b CONDITIONER_BF16=1
cd moshi-rag
nohup .venv/bin/python -m moshi.moshi.server_conditioner --config hf://kyutai/moshika-rag-pytorch-bf16/config.json \
  --moshi-weight hf://kyutai/moshika-rag-pytorch-bf16/model.safetensors --cuda-device 0 \
  --conditioner reference_with_time --port 8001 > ~/statues/moshirag-test/conditioner.log 2>&1 &
for i in $(seq 1 60); do grep -q -E "Uvicorn running|Traceback" ~/statues/moshirag-test/conditioner.log && break; sleep 5; done
tail -1 ~/statues/moshirag-test/conditioner.log
nvidia-smi --query-gpu=memory.used --format=csv,noheader

if [ "$1" = "direct" ]; then
  nohup .venv/bin/python -m moshi.moshi.server --host 127.0.0.1 --port 8998 --static ./client/dist     --init-active-speaker model --batch-size 1 > ~/statues/moshirag-test/direct.log 2>&1 &
  for i in $(seq 1 90); do curl -s -o /dev/null localhost:8998 && break; sleep 5; done
  curl -s -o /dev/null -w "interface web : %{http_code}
" localhost:8998
  exit 0
fi
rm -rf ~/statues/moshirag-test/out
nohup .venv/bin/python -m moshi.moshi.run_inference --input-dir /root/statues/moshirag-test/in \
  --output-dir /root/statues/moshirag-test/out --max-consecutive-silence-frames 40 \
  > ~/statues/moshirag-test/inference.log 2>&1 &
echo "inférence lancée"
