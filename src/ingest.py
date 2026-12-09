"""Indexation : corpus Markdown -> chunks -> embeddings -> index vectoriel sur disque.

Usage : python src/ingest.py
"""
import json
import re

import numpy as np
from openai import OpenAI

import config


def split_sections(text: str) -> list[tuple[str, str]]:
    """Découpe un Markdown en sections (fil des titres, contenu).

    Les titres à l'intérieur d'un bloc de code (```) ne sont pas des titres.
    """
    sections, trail, buffer, in_code = [], [], [], False
    for line in text.splitlines():
        if line.strip().startswith("```"):
            in_code = not in_code
        match = None if in_code else re.match(r"^(#{1,6})\s+(.*)", line)
        if match:
            if "".join(buffer).strip():
                sections.append((" > ".join(trail), "\n".join(buffer)))
            level = len(match.group(1))
            trail = trail[: level - 1] + [match.group(2).strip()]
            buffer = []
        else:
            buffer.append(line)
    if "".join(buffer).strip():
        sections.append((" > ".join(trail), "\n".join(buffer)))
    return sections


def window(words: list[str], size: int, overlap: int) -> list[list[str]]:
    """Fenêtres glissantes de `size` mots, qui se chevauchent de `overlap` mots."""
    if len(words) <= size:
        return [words]
    step = size - overlap
    return [words[i : i + size] for i in range(0, len(words) - overlap, step)]


def build_chunks() -> list[dict]:
    chunks = []
    for path in sorted(config.CORPUS_DIR.glob("*.md")):
        text = path.read_text(encoding="utf-8")
        for heading, body in split_sections(text):
            for part in window(body.split(), config.CHUNK_WORDS, config.CHUNK_OVERLAP):
                content = " ".join(part)
                chunks.append({
                    "id": len(chunks),
                    "source": path.name,
                    "heading": heading,
                    # En-tête de contexte : le chunk garde le nom du document et
                    # sa section, sinon « 72,4 % » seul ne dit pas de quoi il parle.
                    "text": f"Document : {path.stem} | Section : {heading}\n{content}",
                })
    return chunks


def embed(client: OpenAI, texts: list[str], prefix: str, batch: int = 32) -> np.ndarray:
    """Embeddings normalisés (norme 1) : le produit scalaire devient la similarité cosinus."""
    vectors = []
    for i in range(0, len(texts), batch):
        response = client.embeddings.create(
            model=config.EMBED_MODEL,
            input=[prefix + t for t in texts[i : i + batch]],
        )
        vectors.extend(item.embedding for item in response.data)
    matrix = np.array(vectors, dtype=np.float32)
    return matrix / np.linalg.norm(matrix, axis=1, keepdims=True)


def main() -> None:
    client = OpenAI(base_url=config.BASE_URL, api_key=config.API_KEY)
    chunks = build_chunks()
    vectors = embed(client, [c["text"] for c in chunks], config.DOC_PREFIX)

    config.DATA_DIR.mkdir(exist_ok=True)
    np.save(config.INDEX_VECTORS, vectors)
    config.INDEX_CHUNKS.write_text(json.dumps(chunks, ensure_ascii=False, indent=1), encoding="utf-8")

    sources = sorted({c["source"] for c in chunks})
    print(f"{len(chunks)} chunks indexés depuis {len(sources)} documents, "
          f"embeddings de dimension {vectors.shape[1]}.")


if __name__ == "__main__":
    main()
