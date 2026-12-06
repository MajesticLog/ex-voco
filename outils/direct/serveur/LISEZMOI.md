# Configuration d'Unmute pour Ex-Voco

Copies des fichiers en service sur la machine de test (L40S), relevées le 2026-12-06, pour réinstaller ailleurs
(voir `docs/TESTER.md`). Aucun jeton ni mot de passe : un jeton Hugging Face éventuel va dans `.env`.

- `docker-compose.override.yml` : ajouts du projet (voix, LLM Mistral Small 3.2 par llama.cpp, écoute sur 127.0.0.1).
- `voices.yaml` : personnages d'Unmute, avec « Buste-reliquaire » (consigne recopiée par `maj_personnage.py`).
- `tts.toml`, `start_moshi_server_public.sh` : d'après le dépôt Unmute de Kyutai (licence MIT,
  https://github.com/kyutai-labs/unmute, commit c49982e), dossier de voix changé pour `/voix`.
