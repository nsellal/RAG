"""Évaluation : le RAG fait-il mieux que le même LLM sans extraits ?

Pour chaque question de eval/questions.jsonl :
- recherche : le bon document est-il dans les TOP_K chunks retrouvés ? (hit@k)
- réponse : RAG et baseline contiennent-ils toutes les valeurs attendues ?
- questions sans réponse dans le corpus : le modèle dit-il « Je ne sais pas » ?

Usage : python src/evaluate.py            (reprend là où une exécution s'est arrêtée)
        python src/evaluate.py --reset    (repart de zéro)
"""
import csv
import json
import statistics
import sys
import unicodedata

import config
from rag import Rag


def normalize(text: str) -> str:
    """Minuscules, sans accents ni espaces, virgule décimale -> point : « 72,4 % » == « 72.4% »."""
    text = unicodedata.normalize("NFKD", text.lower())
    text = "".join(c for c in text if not unicodedata.combining(c))
    return "".join(text.split()).replace(",", ".").replace(" ", "")


def is_correct(answer: str, expected: list[str]) -> bool:
    refused = normalize(config.REFUSAL) in normalize(answer)
    if not expected:                       # question hors corpus : il faut refuser
        return refused
    return not refused and all(normalize(e) in normalize(answer) for e in expected)


def main() -> None:
    rag = Rag()
    questions = [json.loads(line) for line in (config.EVAL_DIR / "questions.jsonl").open(encoding="utf-8")]
    # Reprenable : chaque question terminée est écrite tout de suite dans results.jsonl,
    # et une relance saute les questions déjà faites. `--reset` repart de zéro.
    progress = config.EVAL_DIR / "results.jsonl"
    if "--reset" in sys.argv:
        progress.unlink(missing_ok=True)
    rows = [json.loads(l) for l in progress.open(encoding="utf-8")] if progress.exists() else []
    done = {r["id"] for r in rows}
    for q in questions:
        if q["id"] in done:
            continue
        with_rag = rag.answer(q["question"])
        without = rag.answer_without_context(q["question"])
        sources = [h["source"] for h in with_rag["sources"]]
        rows.append({
            "id": q["id"],
            "answerable": bool(q["expected"]),
            "hit": q["source"] in sources if q["source"] else None,
            # Plus strict : un des chunks retrouvés contient-il lui-même la réponse attendue ?
            "passage_hit": any(all(normalize(e) in normalize(h["text"]) for e in q["expected"])
                               for h in with_rag["sources"]) if q["expected"] else None,
            "rag_refused": normalize(config.REFUSAL) in normalize(with_rag["answer"]),
            "baseline_refused": normalize(config.REFUSAL) in normalize(without["answer"]),
            "rag_ok": is_correct(with_rag["answer"], q["expected"]),
            "baseline_ok": is_correct(without["answer"], q["expected"]),
            "rag_seconds": round(with_rag["seconds"], 2),
            "question": q["question"],
            "rag_answer": with_rag["answer"],
            "baseline_answer": without["answer"],
            "sources": " | ".join(sources),
        })
        with progress.open("a", encoding="utf-8") as f:
            f.write(json.dumps(rows[-1], ensure_ascii=False) + "\n")
        print(f"{q['id']:>2}  RAG {'✓' if rows[-1]['rag_ok'] else '✗'}  "
              f"sans RAG {'✓' if rows[-1]['baseline_ok'] else '✗'}  {q['question'][:70]}")

    rows.sort(key=lambda r: r["id"])
    with (config.EVAL_DIR / "results.csv").open("w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)

    answerable = [r for r in rows if r["answerable"]]
    unanswerable = [r for r in rows if not r["answerable"]]
    pct = lambda part, whole: f"{100 * sum(part) / len(whole):.0f} % ({sum(part)}/{len(whole)})"
    print("\n| Mesure | RAG | Sans RAG |\n|---|---|---|")
    print(f"| Recherche : bon document dans le top {config.TOP_K} | {pct([r['hit'] for r in answerable], answerable)} | — |")
    print(f"| Recherche : passage contenant la réponse dans le top {config.TOP_K} | {pct([r['passage_hit'] for r in answerable], answerable)} | — |")
    print(f"| Réponses justes ({len(answerable)} questions du corpus) | "
          f"{pct([r['rag_ok'] for r in answerable], answerable)} | {pct([r['baseline_ok'] for r in answerable], answerable)} |")
    wrong = lambda key, ok: [not r[ok] and not r[key] for r in answerable]
    print(f"| Réponses inventées (fausses, sans refus) | {pct(wrong('rag_refused', 'rag_ok'), answerable)} | "
          f"{pct(wrong('baseline_refused', 'baseline_ok'), answerable)} |")
    print(f"| Refus corrects ({len(unanswerable)} questions hors corpus) | "
          f"{pct([r['rag_ok'] for r in unanswerable], unanswerable)} | {pct([r['baseline_ok'] for r in unanswerable], unanswerable)} |")
    print(f"| Temps médian par réponse RAG | {statistics.median(r['rag_seconds'] for r in rows):.1f} s | — |")
    print("\nDétail : eval/results.csv")


if __name__ == "__main__":
    main()
