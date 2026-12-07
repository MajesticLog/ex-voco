# Patch de ajouts/unmute_handler.py (copie du fichier d'Unmute) : l'œuvre ne parle pas en premier ; relance après 10 s.
from pathlib import Path
p = Path("/root/statues/ajouts/unmute_handler.py"); s = p.read_text()
a = "USER_SILENCE_TIMEOUT = 7.0"
b = "USER_SILENCE_TIMEOUT = 10.0  # Statues parlantes (2026-12-07) : 7.0 dans Unmute"
assert s.count(a) == 1; s = s.replace(a, b)
a = '''            logger.info("Generating initial response.")
            await self._generate_response()'''
b = '''            # Statues parlantes (2026-12-07) : l'œuvre ne parle pas en premier ; elle attend le visiteur,
            # et ne relance qu'après USER_SILENCE_TIMEOUT de silence (detect_long_silence).
            pass'''
assert s.count(a) == 1; s = s.replace(a, b)
p.write_text(s); print("ok")
