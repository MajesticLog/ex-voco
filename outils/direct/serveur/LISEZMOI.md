# Configuration d'Unmute pour Ex-Voco

Copies des fichiers en service sur la machine de test (L40S), relevées le 2026-12-06, pour réinstaller ailleurs
(voir `docs/TESTER.md`). Aucun jeton ni mot de passe : un jeton Hugging Face éventuel va dans `.env`.

- `docker-compose.override.yml` : ajouts du projet (voix, LLM Mistral Small 3.2 par llama.cpp, écoute sur 127.0.0.1).
- `voices.yaml` : personnages d'Unmute, avec « Buste-reliquaire » (consigne recopiée par `maj_personnage.py`).
- `tts.toml`, `start_moshi_server_public.sh` : d'après le dépôt Unmute de Kyutai (licence MIT,
  https://github.com/kyutai-labs/unmute, commit c49982e), dossier de voix changé pour `/voix`.

## L'œuvre ne parle pas en premier (2026-12-07)

Unmute fait parler le bot dès l'ouverture de la conversation, puis relance après 7 s de silence. Demande de Zoé :
l'œuvre attend le visiteur, et ne relance qu'après 10 s. Sur la machine :

    docker cp unmute-backend-1:/app/unmute/unmute_handler.py /root/statues/ajouts/unmute_handler.py
    python3 patch_handler.py            # copié dans /root/statues/ajouts/ ; modifie la copie, pas Unmute
    # docker-compose.override.yml, service backend : - ../ajouts/unmute_handler.py:/app/unmute/unmute_handler.py
    cd /root/statues/unmute && docker compose up -d backend

Retour en arrière : retirer la ligne du service backend dans docker-compose.override.yml, puis `docker compose up -d backend`.
