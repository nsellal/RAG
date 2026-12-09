# Architecture du projet

## 1. Flux de données

    Stratégies codées ─┐
                       ├─> bronze/*.csv ─> silver/*.parquet ─> gold/warehouse.duckdb ─> Streamlit
    LLM (LM Studio) ───┘    (brut)          (OBT propre)        (dbt : staging →
                                                                 intermediate → marts)

## 2. Couches

| Couche | Emplacement | Contenu | Règle |
|---|---|---|---|
| Bronze | `bronze/*.csv` (versionnés) | Coups bruts, tels que produits par le moteur de partie et le LLM | Aucune transformation |
| Silver | `silver/*.parquet` | Une seule table (OBT) propre, typée, dédoublonnée, 1 ligne = 1 coup | Script `src/bronze_to_silver.py`, contrôles explicites |
| Gold | `gold/warehouse.duckdb` (non versionnée) | Modèles dbt : `staging` (vues), `intermediate` et `marts` (tables) | Reconstruite par `dbt build` |

## 3. Protocole expérimental

- **Matrice des gains** (Axelrod) : C/C → 3/3 ; D/C → 5/0 ; C/D → 0/5 ; D/D → 1/1.
- **Phase A** : 7 stratégies codées, toutes contre toutes (28 affrontements), 200 tours.
  - Always cooperate, Always defect, Tit for tat, Grim trigger, Random (graine fixe), Pavlov, Tit for two tats.
- **Phase B** : 6 profils IA contre les 7 stratégies codées (42 affrontements), 50 tours.
  - Neutre (référence), Empathique, Calculateur, Rancunier, Vengeur (2 D par trahison subie, puis retour à C), Imitation (on lui décrit Tit for tat).
  - Prompts v2 (21 affrontements de plus) : Rancunier, Vengeur et Imitation décrits par une règle de décision explicite, calquée sur leur stratégie cible. Total phase B : 63 parties.
- **Phase C** : IA contre IA. Les 9 prompts (v1 et v2) toutes contre tous, chacun contre lui-même inclus (45 affrontements), 50 tours.
- **Le nombre de tours n'est pas annoncé** au LLM, pour éviter l'effet de fin de partie.
- **Historique montré au LLM** : les 10 derniers tours + un résumé (total des C/D adverses, scores).
- **Format de réponse** : ligne 1 = `C` ou `D` (seule ligne parsée), ligne 2 = justification. Paramètres : `temperature=0`, `max_tokens` ≈ 60, `reasoning_effort="none"`.
- **Modèle** : `google/gemma-4-e2b` via LM Studio.
- **Évaluation des prompts** :
  - taux de format respecté ;
  - fidélité au profil = % d'accord tour par tour avec une stratégie cible (Rancunier → Grim, Imitation → Tit for tat, Vengeur → stratégie « vengeur » codée comme référence) ;
  - score moyen.

## 4. Conventions

- **Identifiants déterministes** : les 12 premiers caractères du MD5 d'une concaténation de champs séparés par `|` (sans espace).
  - `game_id` = MD5 de `phase|joueur_a|joueur_b|model`, tronqué à 12 caractères (`model` vide en phase A) ; calculé par `calculer_game_id()` dans `src/game.py`.
  - `move_id` (staging) = `game_id_tour_position`, tour sur 3 chiffres (ex. `3f2a9c1b7d4e_007_a`).
- **Horodatages** : UTC, ISO 8601 en bronze, timestamp Unix (secondes) en silver.
- **Aléa** : `random.Random(<id déterministe>)`, pour que les runs soient reproductibles.
- **Chemins** : construits depuis `Path(__file__)` dans `src/config.py`.

## 5. Formats des fichiers

### Bronze : `bronze/coded_moves.csv` (phase A), `bronze/llm_moves.csv` (phase B) et `bronze/ai_vs_ai_moves.csv` (phase C)

Mêmes colonnes dans les trois fichiers. Grain : 1 ligne = 1 coup d'un joueur (2 lignes par tour).
Clé unique : `(game_id, round, position)`.

| Colonne | Contenu |
|---|---|
| `game_id` | MD5 tronqué à 12 caractères de `phase\|joueur_a\|joueur_b\|model` |
| `phase` | `A`, `B` ou `C` |
| `round` | numéro du tour, à partir de 1 |
| `position` | `a` ou `b` (distingue les deux joueurs quand ils portent le même nom) |
| `player`, `opponent` | nom de la stratégie ou `prompt_id` |
| `player_type`, `opponent_type` | `strategy` ou `llm` |
| `move`, `opponent_move` | coups joués (`C` / `D`) |
| `payoff`, `score` | gain du tour, score cumulé du joueur |
| `played_at` | horodatage UTC, ISO 8601 |
| `model`, `prompt_id`, `prompt_text`, `history_shown`, `raw_output`, `move_parsed`, `justification`, `response_time` | lignes d'un joueur LLM uniquement, vide sinon |

- `move` = coup réellement joué ; `move_parsed` = coup lu dans la réponse, vide si inexploitable (on joue alors `D` par défaut).
- `coded_moves.csv` est régénéré entièrement, avec écriture atomique ; `llm_moves.csv` et `ai_vs_ai_moves.csv` sont en ajout seul, reprenables (fichiers séparés : un run de phase C ne peut pas abîmer la phase B).

### Silver : `silver/moves.parquet` (OBT)

Mêmes colonnes et même grain que le bronze. Les trois fichiers sont empilés, puis :
- types : `round`, `payoff`, `score`, `played_at` en `int64` ; `response_time` en `float64` ; le reste en texte ;
- cellules vides converties en `null` ;
- `played_at` converti en timestamp Unix (secondes, UTC) ;
- dédoublonnage sur la clé, en gardant la ligne la plus récente.

Contrôles bloquants : phases connues (`A`, `B`, `C`), parties complètes, coups dans `{C, D}`, gains conformes à la matrice, score égal à la somme cumulée des gains.

## 6. Modèles dbt

Commande : `dbt build --profiles-dir .` depuis la racine (60 PASS : 9 modèles, 51 tests).
Source : `silver.moves` (lecture directe de `silver/moves.parquet`).

| Couche | Modèle | Matérialisation | Grain | Rôle |
|---|---|---|---|---|
| staging | `stg_moves` | vue | 1 coup d'un joueur | Clé `move_id` (`game_id_tour_position`), `trim`, date lisible en heure de Paris |
| intermediate | `int_moves` | table | 1 coup d'un joueur | Mémoire (`prev_*`), `cooperated`, `outcome` (CC/CD/DC/DD), `opponent_payoff`, `is_mirror_move`, `retaliated`, `forgave`, `unprovoked_defection`, `opponent_defect_rate_before`, `profile`, `prompt_version`, `opponent_prompt_version`, `target_move`, `matches_target` |
| marts | `mart_strategy_ranking` | table | 1 stratégie | Classement de la phase A |
| marts | `mart_prompt_evaluation` | table | 1 prompt × 1 modèle | Évaluation des prompts face aux stratégies codées (phase B) : format, fidélité, score, comportements |
| marts | `mart_profile_vs_strategy` | table | 1 prompt × 1 adversaire × 1 modèle | Heatmap de la phase B |
| marts | `mart_round_dynamics` | table | 1 joueur × 1 tour | Évolution de la coopération au fil des tours |
| marts | `mart_ai_vs_coded` | table | 1 joueur × 1 adversaire | IA contre stratégies codées sur les 50 premiers tours |
| marts | `mart_outcomes` | table | 1 joueur × 1 phase × 1 version de prompt adverse | Répartition des issues C/C, C/D, D/C, D/D (équilibre de Nash) |
| marts | `mart_ai_vs_ai` | table | 1 prompt × 1 prompt adverse | Matrice IA contre IA de la phase C (gain, coopération, C/C, D/D) |

Conventions :
- `retaliated`, `forgave` et `unprovoked_defection` ne sont renseignés que si la situation s'est présentée (`null` sinon) : leur moyenne est un taux conditionnel.
- Les marts propres à la phase B filtrent explicitement `phase = 'B'`, pour que l'ajout de la phase C ne change pas leurs chiffres.
- Une partie d'un joueur contre lui-même ne compte qu'une fois dans les marts (`where not is_mirror_move`).
- Les marts ne contiennent que le calcul propre à leur question (filtre, `GROUP BY`, agrégats) : toute colonne réutilisable est calculée dans `int_moves`.
- Clés des marts : macro `make_key([...])`, colonnes du grain jointes par `|`, une valeur nulle devenant une chaîne vide.
- On compare des gains **par tour** (les parties durent 200 tours en phase A et 50 en phases B et C).
- Taux entre 0 et 1, non arrondis (arrondi dans Streamlit).
- Tests : `unique` / `not_null` sur chaque clé, `accepted_values` sur les colonnes catégorielles, macro `not_empty` sur chaque mart.

## 7. Arborescence

    .
    ├── README.md
    ├── AGENTS.md                 guide de travail (agents IA, règles git)
    ├── documentation/ARCHITECTURE.md
    ├── bronze/                   coded_moves.csv, llm_moves.csv, ai_vs_ai_moves.csv (versionnés)
    ├── silver/moves.parquet      OBT
    ├── gold/                     warehouse.duckdb (généré, non versionné)
    ├── dashboard/
    │   ├── dashboard.py          application Streamlit (page principale)
    │   ├── pages/                ingenierie_des_donnees.py (pipeline, lineage, choix)
    │   ├── images/               captures d'écran affichées par la page
    │   └── DASHBOARD.md          documentation du tableau de bord
    ├── src/
    │   ├── config.py             chemins, matrice des gains, configuration du LLM
    │   ├── strategies.py         les 7 stratégies codées (+ vengeur de référence)
    │   ├── game.py               moteur de partie
    │   ├── prompts.py            prompts versionnés des profils IA
    │   ├── llm_player.py         appel au LLM et lecture de la réponse
    │   ├── test_llm.py           vérifie que LM Studio répond
    │   ├── run_coded.py          phase A → bronze
    │   ├── run_llm.py            phase B → bronze
    │   ├── run_ai_vs_ai.py       phase C → bronze
    │   ├── bronze_to_silver.py   bronze → silver
    │   ├── macros/               generate_schema_name, make_key, test not_empty
    │   └── models/
    │       ├── staging/          _sources.yml, stg_moves
    │       ├── intermediate/     int_moves
    │       └── marts/            7 marts (un par question métier)
    ├── dbt_project.yml
    ├── profiles.yml              DuckDB → gold/warehouse.duckdb
    ├── .streamlit/config.toml    charte claire
    └── requirements.txt          versions figées
