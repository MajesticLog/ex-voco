#!/bin/bash
# Arrête le test MoshiRAG et relance Unmute (Mistral, reconnaissance vocale, voix).
for pid in $(ps -eo pid,args | awk '/python -m moshi\.moshi\./ && !/awk/ {print $1}'); do kill $pid; done
docker rm -f recherche-qwen >/dev/null 2>&1 || true
sleep 5
cd ~/statues/unmute && docker compose start llm stt tts backend 2>/dev/null
for i in $(seq 1 30); do curl -s localhost/api/v1/health | grep -q '"ok":true' && break; sleep 5; done
curl -s localhost/api/v1/health; echo
