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

## Mise en ligne (2026-12-08)

- **Traefik d'Unmute** sur `127.0.0.1:8081` (et plus 80, pris par Caddy) : `docker-compose.override.yml`.
  Unmute brut depuis ce PC : `ssh -N -L 8080:localhost:8081 root@ADRESSE_DU_SERVEUR`, puis http://localhost:8080.
- **STT à 2 places** (`stt.toml`, `batch_size = 2`, monté par l'override) : avec 1, la 2e conversation était coupée
  par Unmute (« Too many people are connected to service 'stt' »). Coût mesuré : environ 0,1 Go de mémoire graphique.
- **Relais en service systemd** (`relais-statues.service`, copié dans `/etc/systemd/system/`) : redémarre seul.
  Réglages dans `/root/statues/relais/acces.env` (droits 600, jamais dans git) :
  `CLE_ACCES=…` (clé du lien à donner), `MAX_CONVERSATIONS=2`. `JOURNAL_PHRASES=1` seulement pour des tests.
  Commandes : `systemctl restart relais-statues`, `journalctl -u relais-statues -n 50`.
  Lire la clé : `grep CLE_ACCES /root/statues/relais/acces.env`.
- **Conteneurs d'Unmute** : `docker update --restart unless-stopped` (redémarrent après une panne ou un redémarrage).
- **Caddy** (dépôt officiel, https://caddyserver.com/docs/install#debian-ubuntu-raspbian) : https et `wss://…/relais`
  vers le relais. Voir `Caddyfile`.

## Consignes anglaises et gabarit d'Unmute (2026-12-11)

- **Consignes** : le relais prend `OEUVRE.en.md` (et `instructions.en.md` pour le buste) quand la page est en anglais ;
  sinon la version française. Fichiers dans `/root/statues/consignes/` et `/root/statues/`, produits par
  `outils/personnage/assembler.py`.
- **Gabarit « statue » d'Unmute** (`outils/direct/patch_unmute_statue.py`) : une version française et une anglaise,
  choisies selon la langue ; plus de section « premier message » (le bonjour est une vidéo enregistrée). Pour
  réappliquer : `git checkout unmute/llm/system_prompt.py`, `python3 unmute/patch_unmute_statue.py`, puis
  `docker compose restart backend`. Ancienne version : `/root/statues/system_prompt.avant_2026-12-11.py`.
- **Capacité** : STT et TTS à 2 places (`ajouts/stt.toml`, `ajouts/tts.toml`), Mistral (llama.cpp) à 4. Deux
  conversations simultanées vérifiées le 2026-12-11 avec deux `tester_relais.py` lancés ensemble sur le serveur
  (relais sur `ws://127.0.0.1:8767?cle=…`).
- **Pas de limite de durée** : une conversation laissée ouverte garde sa place (à corriger, voir `TODO.md`).
