# RAG sur mes projets data : un assistant qui répond à partir de ma documentation

**Question posée :** un petit LLM local répond-il mieux sur mes projets quand on lui donne
les bons extraits de documentation (RAG) que lorsqu'il répond de mémoire ? Et sait-il dire
« Je ne sais pas » quand la réponse n'est pas dans les documents ?

Le corpus est la documentation de quatre de mes projets de Mastère : FinancePred, Trivial
Poursuite (benchmark de LLM), Dilemme du prisonnier et le cas Crédipar (6 fichiers
Markdown, environ 10 600 mots). Tout tourne en local avec LM Studio : aucune donnée
ne sort de l'ordinateur.

## Résultats

30 questions, Gemma 4 12B en local, même modèle et même consigne avec et sans RAG :

| Mesure | RAG | Sans RAG |
|---|---|---|
| Recherche : bon document dans le top 4 | 100 % (26/26) | — |
| Recherche : passage contenant la réponse dans le top 4 | 92 % (24/26) | — |
| **Réponses justes** (26 questions du corpus) | **88 % (23/26)** | 0 % (0/26) |
| **Réponses inventées** (fausses, sans refus) | **0 % (0/26)** | 12 % (3/26) |
| Refus corrects (4 questions hors corpus) | 100 % (4/4) | 100 % (4/4) |
| Temps médian par réponse | 8,1 s | — |

*Deux exécutions complètes donnent exactement les mêmes résultats.*

Ce qu'on en retient :

- **Le RAG fait passer le modèle de 0 à 23 bonnes réponses sur 26.** Sans extraits, il ne
  connaît évidemment pas mes projets : il refuse 23 fois, et invente 3 fois (« le modèle
  Llama-3 » au lieu de Gemma 4 E2B, un profil « Expert » qui n'existe pas).
- **Avec RAG, aucune réponse inventée.** Les 3 échecs sont des « Je ne sais pas ». La
  consigne « réponds uniquement à partir des extraits » est respectée : quand le bon passage
  manque, le modèle refuse au lieu de deviner.
- **Les échecs viennent surtout de la recherche, pas du LLM.** Le bon document est toujours
  retrouvé, mais pour 2 questions (part des catégories *Entertainment* ; encodage du fichier
  français de Crédipar) le passage précis qui contient la réponse n'est pas dans le top 4.
  Une mesure au niveau du document (100 %) cache ce défaut ; d'où la seconde mesure, au
  niveau du passage (92 %).
- **Un seul échec de génération** : pour la fidélité du profil Rancunier (83 % → 99 %), le
  bon passage est bien retrouvé, mais le modèle répond « Je ne sais pas ». La réponse y figure
  au milieu de nombreux autres pourcentages (83 %, 80 %, 69 %, 99 %, 91 %, 87 %) ; la cause
  exacte reste à analyser.

## Architecture

```
corpus/*.md ──> découpage ──> embeddings ──> index vectoriel (data/)
                (sections,     nomic-embed-     matrice NumPy normalisée
                 fenêtres de   text-v1.5        + texte des chunks
                 180 mots)
                                   │
question ──> embedding ──> similarité cosinus ──> top 4 chunks ──> Gemma 4 12B ──> réponse
                                                  (numérotés)     (temperature=0)   + sources [n]
```

| Étape | Fichier | Choix |
|---|---|---|
| Indexation | `src/ingest.py` | Découpage par section Markdown, puis fenêtres de 180 mots avec 40 mots de chevauchement. Chaque chunk commence par le nom du document et le fil des titres, sinon « 72,4 % » seul ne dit pas de quoi il parle. |
| Embeddings | `src/ingest.py` | `nomic-embed-text-v1.5` (768 dimensions), avec ses préfixes `search_document:` / `search_query:`. Vecteurs normalisés : le produit scalaire est la similarité cosinus. |
| Recherche | `src/rag.py` | Top 4 par similarité cosinus, sur une matrice NumPy. Pas de base vectorielle externe : avec ~100 chunks, un produit matriciel suffit et reste lisible. |
| Génération | `src/rag.py` | Gemma 4 12B, `temperature=0`, `reasoning_effort="none"`. Consigne : répondre uniquement à partir des extraits, citer `[n]`, sinon « Je ne sais pas ». |
| Évaluation | `src/evaluate.py` | 30 questions écrites à la main (`eval/questions.jsonl`) : 26 dont la réponse est dans le corpus, 4 hors corpus. Baseline : le même modèle, la même question, sans extraits. |

## Méthodologie de l'évaluation

- **Recherche (hit@4)** : le document qui contient la réponse figure-t-il parmi les 4 chunks retrouvés ?
- **Réponse juste** : la réponse contient toutes les valeurs attendues (ex. `5297`, `72.4`),
  après normalisation (minuscules, sans accents ni espaces, virgule décimale → point).
  Une réponse « Je ne sais pas » à une question du corpus compte comme fausse.
- **Refus correct** : sur les 4 questions hors corpus, le modèle doit répondre « Je ne sais pas ».
- Script reprenable : chaque question terminée est écrite dans `eval/results.jsonl` ; une
  relance saute les questions déjà faites. LM Studio peut se bloquer quand il change de
  modèle chargé : chaque appel a un délai maximal de 90 s et 2 nouvelles tentatives.

## Installation et exécution

Prérequis : Python 3.14 et LM Studio, avec `google/gemma-4-12b-qat` et
`text-embedding-nomic-embed-text-v1.5` disponibles, serveur démarré (onglet Developer).

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt

python src/ingest.py                         # construit l'index (data/)
python src/rag.py "Quel modèle joue au dilemme du prisonnier ?"
python src/evaluate.py                       # 30 questions, RAG contre baseline
```

## Limites

- **Petit jeu d'évaluation** : 30 questions écrites à la main, par moi, sur un petit corpus
  (6 documents, 95 chunks). Un écart de 1 question vaut ~4 points : les pourcentages sont
  indicatifs.
- **Notation par chaîne de caractères** : une réponse est juste si elle contient les
  valeurs attendues. C'est strict et reproductible, mais une reformulation juste peut être
  comptée fausse (la baseline répond « le rendement » quand la réponse attendue est « les
  log-rendements »), et l'inverse est possible si un nombre apparaît par hasard.
- **Un seul modèle et un seul réglage** : Gemma 4 12B, top 4, chunks de 180 mots. Je n'ai pas
  encore testé d'autres valeurs.
- **Pas de base vectorielle** : la recherche est un produit matriciel NumPy, adapté à ~100
  chunks mais pas à des millions.
- **Le corpus parle de moi** : il a été choisi pour que la baseline ne puisse pas connaître
  les réponses. Sur un corpus public, l'écart avec la baseline serait plus faible.

Pistes suivantes : faire varier le top k et la taille des chunks pour récupérer les 2
passages manqués ; ajouter une recherche par mots-clés (BM25) à côté des embeddings ;
mesurer la variabilité avec plusieurs modèles ; passer à une vraie base vectorielle
(Chroma, ou Vertex AI Vector Search sur GCP).

## Auteur

**Nassim Sellal** : étudiant en Mastère Big Data & IA (Sup de Vinci Bordeaux). Projet
développé avec l'aide de Claude.
