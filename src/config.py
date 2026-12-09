"""Configuration commune : chemins, modèles LM Studio, paramètres du RAG."""
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
CORPUS_DIR = ROOT / "corpus"          # documents sources (Markdown)
DATA_DIR = ROOT / "data"              # index vectoriel généré (non versionné)
EVAL_DIR = ROOT / "eval"              # jeu de questions et résultats

INDEX_VECTORS = DATA_DIR / "index.npy"     # matrice des embeddings (1 ligne = 1 chunk)
INDEX_CHUNKS = DATA_DIR / "chunks.json"    # texte et métadonnées de chaque chunk

# LM Studio expose une API compatible OpenAI (onglet Developer > Start Server)
BASE_URL = "http://localhost:1234/v1"
API_KEY = "lm-studio"                      # ignorée par LM Studio, exigée par le client
EMBED_MODEL = "text-embedding-nomic-embed-text-v1.5"
LLM_MODEL = "google/gemma-4-12b-qat"

# nomic-embed-text attend un préfixe différent pour les documents et les questions
DOC_PREFIX = "search_document: "
QUERY_PREFIX = "search_query: "

# Découpage : fenêtres de mots avec chevauchement, à l'intérieur d'une section
CHUNK_WORDS = 180
CHUNK_OVERLAP = 40

TOP_K = 4                                  # nombre de chunks donnés au LLM
REFUSAL = "Je ne sais pas"                 # réponse attendue si le contexte ne suffit pas

# LM Studio peut se bloquer (ex. quand il décharge un modèle pour en charger un autre) :
# on coupe un appel au bout de TIMEOUT_S secondes, et le client réessaie 2 fois.
TIMEOUT_S = 90
