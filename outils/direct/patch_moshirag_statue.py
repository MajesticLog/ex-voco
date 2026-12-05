"""Patch de MoshiRAG (à lancer à la racine du dépôt moshi-rag) : la variable d'environnement
STATUE_REFERENCE_PROMPT, si elle est définie, donne le fichier de consigne du LLM de recherche
(à la place des modèles fournis par Kyutai). Sert à donner la fiche du buste et les règles
« établi / supposé » au LLM qui écrit les références. Idempotent.
"""

from pathlib import Path

p = Path("moshi/moshi/llm/utils.py")
s = p.read_text()
ANCIEN = """        prompt = load_reference_prompt_template(filename=str(ref_path))
    elif prompt_type == "reference_summarization":"""
NOUVEAU = """        # Statues parlantes : consigne propre au personnage, si fournie
        import os
        ref_path = os.environ.get("STATUE_REFERENCE_PROMPT") or ref_path
        prompt = load_reference_prompt_template(filename=str(ref_path))
    elif prompt_type == "reference_summarization":"""
if "STATUE_REFERENCE_PROMPT" not in s:
    assert s.count(ANCIEN) == 1, "patch non appliqué : le code de MoshiRAG a changé"
    p.write_text(s.replace(ANCIEN, NOUVEAU))
    print("patch appliqué (consigne)")
else:
    print("déjà appliqué (consigne)")

# 2. Tokenizer Llama 3.2 : le dépôt de Meta est en accès restreint. La variable LLAMA_TOKENIZER
# indique un dossier local avec les mêmes fichiers (copie unsloth, licence Llama 3.2 ; décision de Zoé).
p = Path("moshi/moshi/conditioners/arc_encoder.py")
s = p.read_text()
ANCIEN = 'tokenizer_name: str = "meta-llama/Llama-3.2-3B-Instruct"'
NOUVEAU = 'tokenizer_name: str = __import__("os").environ.get("LLAMA_TOKENIZER", "meta-llama/Llama-3.2-3B-Instruct")'
if "LLAMA_TOKENIZER" not in s:
    assert s.count(ANCIEN) == 2, "patch non appliqué : le code de MoshiRAG a changé"
    p.write_text(s.replace(ANCIEN, NOUVEAU))
    print("patch appliqué (tokenizer)")
else:
    print("déjà appliqué (tokenizer)")

# 3. Conditionneur en bf16 (variable CONDITIONER_BF16=1) : en précision complète il occupe 23,6 Go
# et ne tient pas sur une seule L40S avec Moshika. Son calcul se fait déjà en autocast bf16.
p = Path("moshi/moshi/server_conditioner.py")
s = p.read_text()
ANCIEN = """                logger.info("Loading weights for %s", _name)
                load_weights()
"""
NOUVEAU = ANCIEN + """        if __import__("os").environ.get("CONDITIONER_BF16"):
            self.condition_provider.to(torch.bfloat16)
            torch.cuda.empty_cache()
            logger.info("Conditioner weights cast to bfloat16")
"""
if "CONDITIONER_BF16" not in s:
    assert s.count(ANCIEN) == 1, "patch non appliqué : le code de MoshiRAG a changé"
    p.write_text(s.replace(ANCIEN, NOUVEAU))
    print("patch appliqué (bf16)")
else:
    print("déjà appliqué (bf16)")
