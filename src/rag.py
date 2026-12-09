"""Recherche + génération : retrouve les chunks proches d'une question et fait répondre le LLM
à partir d'eux seuls, en citant ses sources.

Usage : python src/rag.py "Combien de questions le projet Trivial a-t-il collectées ?"
"""
import json
import sys
import time

import numpy as np
from openai import OpenAI

import config
from ingest import embed

SYSTEM_RAG = (
    "Tu réponds aux questions sur les projets data de Nassim Sellal. "
    "Utilise UNIQUEMENT les extraits fournis. Réponds en une ou deux phrases, en français, "
    "et cite les extraits utilisés entre crochets, par exemple [2]. "
    f"Si les extraits ne contiennent pas la réponse, réponds exactement : « {config.REFUSAL}. »"
)

SYSTEM_BASELINE = (
    "Tu réponds aux questions sur les projets data de Nassim Sellal. "
    "Réponds en une ou deux phrases, en français. "
    f"Si tu ne connais pas la réponse, réponds exactement : « {config.REFUSAL}. »"
)


class Rag:
    def __init__(self) -> None:
        if not config.INDEX_VECTORS.exists():
            sys.exit("Index absent : lancer d'abord `python src/ingest.py`.")
        self.client = OpenAI(base_url=config.BASE_URL, api_key=config.API_KEY,
                             timeout=config.TIMEOUT_S, max_retries=2)
        self.vectors = np.load(config.INDEX_VECTORS)
        self.chunks = json.loads(config.INDEX_CHUNKS.read_text(encoding="utf-8"))

    def retrieve(self, question: str, k: int = config.TOP_K) -> list[dict]:
        query = embed(self.client, [question], config.QUERY_PREFIX)[0]
        scores = self.vectors @ query                  # similarité cosinus (vecteurs normalisés)
        best = np.argsort(scores)[::-1][:k]
        return [{**self.chunks[i], "score": float(scores[i])} for i in best]

    def _chat(self, system: str, user: str) -> str:
        response = self.client.chat.completions.create(
            model=config.LLM_MODEL,
            messages=[{"role": "system", "content": system}, {"role": "user", "content": user}],
            temperature=0,
            # Sans ce réglage, Gemma 4 consomme ses tokens à « réfléchir » et peut renvoyer
            # une réponse vide (constaté sur le projet Dilemme du prisonnier).
            reasoning_effort="none",
        )
        return (response.choices[0].message.content or "").strip()

    def answer(self, question: str) -> dict:
        start = time.perf_counter()
        hits = self.retrieve(question)
        context = "\n\n".join(f"[{n}] {h['text']}" for n, h in enumerate(hits, start=1))
        text = self._chat(SYSTEM_RAG, f"Extraits :\n{context}\n\nQuestion : {question}")
        return {"answer": text, "sources": hits, "seconds": time.perf_counter() - start}

    def answer_without_context(self, question: str) -> dict:
        """Baseline : le même modèle, la même question, sans extraits."""
        start = time.perf_counter()
        text = self._chat(SYSTEM_BASELINE, question)
        return {"answer": text, "sources": [], "seconds": time.perf_counter() - start}


def main() -> None:
    if len(sys.argv) < 2:
        sys.exit('Usage : python src/rag.py "votre question"')
    result = Rag().answer(" ".join(sys.argv[1:]))
    print(result["answer"], "\n")
    for n, hit in enumerate(result["sources"], start=1):
        print(f"[{n}] {hit['source']} > {hit['heading']}  (similarité {hit['score']:.3f})")


if __name__ == "__main__":
    main()
