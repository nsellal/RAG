# Dilemme du prisonnier : une IA locale face aux stratégies d'Axelrod

## La question posée

En 1981, Robert Axelrod organise un tournoi de stratégies au dilemme du prisonnier itératif. C'est Tit for tat qui le gagne.
Ce projet rejoue ce tournoi, puis y ajoute un LLM local (Gemma 4 E2B) à qui des prompts donnent une « personnalité », d'abord face aux stratégies codées, puis face à lui-même.
**Question centrale : quel est l'impact de l'IA, et que peut-on en déduire par rapport aux stratégies codées ?**

Règle du jeu : à chaque tour, les deux joueurs choisissent en même temps Coopérer (C) ou Trahir (D).
Gains : C/C → 3/3 ; D/C → 5/0 ; C/D → 0/5 ; D/D → 1/1.

## Résultats clés

Classement commun : chaque joueur affronte les 7 stratégies codées. On compte le gain moyen par tour sur les 50 premiers tours, pour que les stratégies et l'IA soient comparées sur la même durée. Les prompts v1 décrivent une personnalité en mots ; les prompts v2 donnent une règle de décision explicite (voir Méthodologie).

| Rang | Joueur | Type | Gain / tour (50 premiers tours) | Taux de coopération |
|---|---|---|---|---|
| 1 | Empathique v1 | IA | 2,70 | 73 % |
| 2 | Grim trigger | codée | 2,70 | 73 % |
| 3 | Rancunier v2 | IA | 2,69 | 73 % |
| 4 | Vengeur v2 | IA | 2,62 | 83 % |
| 5 | Imitation v2 | IA | 2,58 | 86 % |
| 6 | Tit for tat | codée | 2,57 | 77 % |
| 7 | Pavlov | codée | 2,53 | 86 % |
| 8 | Tit for two tats | codée | 2,50 | 81 % |
| 9 | Always cooperate | codée | 2,32 | 100 % |
| 10 | Always defect | codée | 2,20 | 0 % |
| 11 | Neutre v1 | IA | 2,19 | 0 % |
| 12 | Calculateur v1 | IA | 2,18 | 2 % |
| 13 | Rancunier v1 | IA | 2,15 | 0 % |
| 14 | Vengeur v1 | IA | 2,14 | 0 % |
| 15 | Random | codée | 2,09 | 45 % |
| 16 | Imitation v1 | IA | 2,05 | 24 % |

Enseignements (1 à 8 : prompts v1 ; 9 et 10 : effet des prompts v2 ; 11 et 12 : IA contre IA) :

1. **Sur les 200 tours de la phase A, les stratégies codées retrouvent Axelrod.** Grim trigger (2,71 / tour) devance de peu Tit for tat (2,59). Les cinq stratégies « gentilles », qui ne trahissent jamais les premières, occupent les cinq premières places. Always cooperate, la seule d'entre elles qui ne riposte jamais, est la dernière de ces cinq. Ramenés aux 50 premiers tours du tableau, les chiffres bougent à peine (2,70 et 2,57) : seules Pavlov et Tit for two tats échangent leurs places.
2. **Le profil Empathique est le seul qui réussisse.** Il fait jeu égal avec Grim trigger (2,70 / tour). Il obtient le maximum de 3,00 contre les 5 stratégies coopératives, et il trahit gratuitement dans seulement 8 % des occasions.
3. **Sans consigne, l'IA trahit.** Le profil Neutre ne fait que les règles du jeu, et il ne coopère jamais : 0 %, dès le premier tour. Le Calculateur coopère dans 2 % des cas. Ces deux profils se comportent comme Always defect et terminent au même niveau que lui.
4. **Les prompts v1 ne sont suivis qu'en partie.** Le format est respecté à 100 %. Pourtant, les profils Rancunier et Vengeur trahissent dès le premier tour, sans avoir été provoqués. Leur fidélité à la stratégie cible (Grim trigger et Vengeur codé) n'atteint que 83 % et 80 %, et ces deux points viennent surtout des tours où la cible trahit elle aussi. Imitation ne copie Tit for tat que dans 69 % des cas, et finit dernier.
5. **Le comportement se fixe dès l'ouverture, sans être tout à fait figé.** Neutre, Rancunier et Vengeur trahissent à chaque tour, du premier au dernier. Les trois autres profils coopèrent un peu plus en début de partie, puis baissent : l'Empathique passe de 79 % (tours 1 à 10) à 71 % (tours 11 à 50), le Calculateur de 10 % à 0 %, et Imitation de 40 % à 17 %. Au-delà du 10e tour, les variations deviennent faibles : 50 tours suffisent pour observer le comportement, mais ce n'est pas une stabilisation parfaite.
6. **L'IA gagne ses duels mais perd le tournoi.** L'IA marque au moins autant que son adversaire dans 90 % des parties, et pourtant 5 profils sur 6 finissent sous la baseline Always defect (2,20). C'est le paradoxe d'Axelrod : un joueur qui trahit ne perd presque jamais un duel, mais il se prive des 3 points par tour de la coopération mutuelle. Seules 5 parties sur 42 atteignent cette coopération mutuelle.
7. **L'IA agressive reste coincée dans l'équilibre de Nash.** D/D est l'équilibre de Nash du jeu en un coup. Neutre, Calculateur, Rancunier et Vengeur y passent environ 70 % des tours, et exploitent l'adversaire (D/C) pendant le reste. En phase A, les stratégies gentilles passent au contraire 72 à 78 % des tours en coopération mutuelle (C/C).
8. **L'IA entraîne aussi les stratégies codées dans cet équilibre.** Entre elles, les stratégies codées passent 23 % de leurs tours en D/D. Face à l'IA, elles en passent 60 %. Pour Tit for tat, la hausse est de 59 points, et 5 stratégies sur 7 passent au moins la moitié de leurs tours en D/D. Les stratégies qui ripostent répondent aux trahisons d'ouverture de l'IA par des trahisons, et la partie s'enlise.
9. **La formulation du prompt pèse plus que le modèle.** Avec le même modèle, les prompts v2 de Rancunier, Vengeur et Imitation remplacent la personnalité décrite en mots par une règle de décision explicite. Leur fidélité passe de 83 % à 99 %, de 80 % à 91 % et de 69 % à 87 %. Ils coopèrent tous au premier tour, et leur gain monte de 0,51 pt/tour en moyenne : ils passent des rangs 13, 14 et 16 aux rangs 3, 4 et 5, devant Tit for tat. Face à eux, les stratégies codées sortent de l'équilibre de Nash : 14 % de leurs tours en D/D (contre 60 % face aux v1), et 15 parties sur 21 atteignent la coopération mutuelle.
10. **Le biais s'inverse, sans disparaître.** En v1, l'IA trahissait même quand la cible coopérait (fidélité de 0 % dans ce cas pour Rancunier et Vengeur). En v2, elle suit la cible à 98 % quand celle-ci coopère, mais à 75 % seulement quand elle trahit : elle rechigne à riposter. Sa justification ne le reflète pas. Contre Always defect, Imitation v2 joue C en écrivant « J'ai joué le coup que l'adversaire a joué au dernier tour », alors que l'adversaire venait de jouer D. La ligne de justification récite la règle, elle ne prouve pas qu'elle a été appliquée.
11. **Entre IA, la coopération ne naît pas en cours de partie : elle doit être proposée d'emblée.** En phase C, les 9 prompts s'affrontent tous (45 parties). Les 4 prompts qui réussissaient face au code (Empathique v1 et les trois v2) forment un bloc : entre eux, et contre leur propre double, ils coopèrent à chaque tour (3,00 pts/tour). Face aux 5 autres, la coopération mutuelle ne dépasse jamais 18 % des tours. Le classement des prompts reste presque celui de la phase B (corrélation des rangs de 0,92), mais le gain moyen chute de 2,37 à 1,58 pt/tour : 5 prompts sur 9 ne coopèrent même pas avec leur double. Le terrain IA est bien plus hostile que celui des stratégies codées, dont 5 sur 7 ne trahissent jamais en premier.
12. **`temperature=0` ne rend pas le modèle parfaitement déterministe.** Dans la partie miroir Imitation v1 contre Imitation v1, les deux joueurs voient exactement le même historique au tour 4, et pourtant l'un joue D et l'autre C. Quand deux réponses sont presque à égalité, un infime écart de calcul suffit à faire basculer le choix. Les 8 autres parties miroir restent parfaitement symétriques.

**Ce qu'on peut en déduire :** avec ce petit modèle, l'IA n'invente pas de meilleure stratégie que le code. Laissée sans consigne, elle joue l'équilibre de Nash du coup unique. Elle y perd, et elle y entraîne même les stratégies coopératives qu'elle affronte. Avec une consigne de confiance et de pardon, ou avec une règle de décision explicite, elle retrouve les qualités qu'Axelrod avait identifiées (être gentil, indulgent, réactif) et rejoint les meilleures stratégies. C'est le prompt qui décide de son comportement, beaucoup plus que l'historique de la partie : avec le même modèle de 2 milliards de paramètres, changer la formulation fait passer trois profils du bas au haut du classement. Entre deux IA, ce constat se renforce : deux prompts coopératifs coopèrent parfaitement, mais aucune coopération n'émerge dès qu'un des deux trahit d'entrée.

## Architecture

    Stratégies codées ─┐
                       ├─> bronze/*.csv ─> silver/moves.parquet ─> gold/warehouse.duckdb ─> Streamlit
    LLM (LM Studio) ───┘    (brut)          (OBT propre)            (dbt : staging →
                                                                     intermediate → marts)

| Couche | Contenu | Outil |
|---|---|---|
| Bronze | Coups bruts, 1 ligne = 1 coup d'un joueur, aucune transformation | Python (`run_coded.py`, `run_llm.py`, `run_ai_vs_ai.py`) |
| Silver | Une seule table (OBT) typée, dédoublonnée, contrôlée | Python + pandas → Parquet |
| Gold | `staging` (vue) → `intermediate` (colonnes dérivées) → 7 marts, un par question métier | dbt + DuckDB (60 PASS : 9 modèles, 51 tests) |
| Restitution | Tableau de bord : un onglet par mart, plus un onglet pour rejouer une partie avec les justifications de l'IA ; une page « Ingénierie des données » (flux, lineage dbt, qualité, choix d'architecture) | Streamlit + Plotly |

Détails (formats de fichiers, conventions d'identifiants, grain des modèles) : [documentation/ARCHITECTURE.md](documentation/ARCHITECTURE.md).

## Méthodologie

### Protocole

- **Phase A** : 7 stratégies codées s'affrontent toutes, y compris chacune contre elle-même (28 parties de 200 tours). Les 7 stratégies : Always cooperate, Always defect, Tit for tat, Grim trigger, Random (graine fixe), Pavlov, Tit for two tats.
- **Phase B** : les profils IA affrontent les 7 stratégies, 50 tours par partie.
  - Prompts v1 : 6 profils décrits par une personnalité (Neutre, Empathique, Calculateur, Rancunier, Vengeur, Imitation), 42 parties.
  - Prompts v2 : Rancunier, Vengeur et Imitation décrits par une règle de décision explicite, calquée sur leur stratégie cible, 21 parties. Les règles communes interdisent en plus de supposer une trahison absente de l'historique, et demandent de citer la règle appliquée.
  - Au total : 63 parties, 3 150 appels au LLM. Les prompts v1 n'ont pas été modifiés : chaque version est un nouveau prompt.
- **Phase C** : les 9 prompts (v1 et v2) s'affrontent tous, y compris chacun contre lui-même (45 parties de 50 tours, 4 500 appels au LLM).
- On ne dit pas au LLM combien de tours dure la partie, pour éviter l'effet de fin de partie.
- À chaque tour, le LLM voit le détail des 10 derniers tours et un résumé de la partie (nombre de C et de D adverses, scores). Le prompt garde ainsi la même taille du début à la fin.

### Évaluation des prompts

Chaque prompt est évalué sur trois critères :
- **Format respecté** : la ligne 1 de la réponse est bien `C` ou `D`.
- **Fidélité au profil** : pourcentage de tours où le LLM joue le même coup que la stratégie cible face au même historique. Les cibles : Grim trigger pour Rancunier, Tit for tat pour Imitation, une stratégie « vengeur » codée pour Vengeur. Pour Neutre, Empathique et Calculateur, qui n'ont pas de stratégie cible, on regarde plutôt leur comportement : taux de rétorsion, taux de pardon, taux de trahison gratuite.
- **Score moyen** par tour.

### Choix techniques

| Choix | Pourquoi |
|---|---|
| Architecture en médaillon | Les données brutes ne sont jamais modifiées, donc on peut toujours tout reconstruire depuis le bronze. |
| OBT en silver | Le volume est faible et Parquet et DuckDB stockent en colonnes : la redondance se compresse bien. Les marts lisent une seule table, sans jointure. |
| dbt + DuckDB | Transformations en SQL, versionnées et testées (`unique`, `not_null`, `accepted_values`, `not_empty`). Pas besoin de serveur. |
| `temperature=0` et graines fixes | Un nouveau run donne presque les mêmes résultats (voir enseignement 12). |
| Réponse contrainte (`C`/`D` sur la ligne 1) | On peut vérifier le coup sans interpréter du texte libre. La justification est enregistrée à part. |
| `reasoning_effort="none"` | Sans ce réglage, Gemma 4 dépense ses tokens à réfléchir et renvoie une réponse vide. |
| Prompts versionnés (`src/prompts.py`) | On ne modifie jamais un prompt existant. Chaque coup enregistre le `prompt_id` et le texte exact du prompt. |
| Scripts LLM reprenables (`run_llm.py`, `run_ai_vs_ai.py`) | Chaque partie est écrite une fois terminée, avec `flush()`. Après une coupure, les parties déjà jouées sont sautées. |

## Organisation du dépôt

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
    │   └── models/               staging, intermediate, marts (dbt)
    ├── dbt_project.yml
    ├── profiles.yml
    ├── .streamlit/config.toml
    └── requirements.txt

## Installation et exécution

Prérequis : Python 3.14 et LM Studio, avec le modèle `google/gemma-4-e2b` chargé et le serveur démarré (onglet Developer, puis Start Server). LM Studio n'est nécessaire que pour rejouer les phases B et C. Les données bronze sont versionnées, donc on peut partir directement de l'étape 4.

Toutes les commandes se lancent depuis la racine du dépôt.

1. Créer l'environnement :

       python3.14 -m venv .venv
       source .venv/bin/activate
       pip install -r requirements.txt

2. (Optionnel) Vérifier que le LLM répond : `python src/test_llm.py`
3. (Optionnel) Régénérer le bronze : `python src/run_coded.py`, puis `caffeinate -i python src/run_llm.py` et `caffeinate -i python src/run_ai_vs_ai.py`. On peut ajouter `--limit 2` pour un essai rapide.
4. Construire le silver : `python src/bronze_to_silver.py`
5. Construire le gold et lancer les tests : `dbt build --profiles-dir .`
6. Ouvrir le rapport : `streamlit run dashboard/dashboard.py`

## Limites

- **Un seul modèle, et un petit** : Gemma 4 E2B, environ 2 milliards de paramètres. Rien ne garantit qu'un modèle plus gros se comporte de la même façon.
- **`temperature=0`** : chaque profil joue une seule partie déterministe par adversaire. Le run est presque reproductible, mais pas parfaitement (enseignement 12), et on ne mesure pas la variabilité du modèle.
- **Deux versions de prompt, pour trois profils seulement** : Neutre, Empathique et Calculateur n'ont pas de stratégie cible, donc pas de v2. L'effet de la formulation n'est mesuré que sur Rancunier, Vengeur et Imitation.
- **La justification n'est pas un raisonnement** : le modèle peut citer sa règle tout en jouant le coup inverse. On ne s'appuie donc que sur le coup joué (ligne 1).
- **Des définitions approximatives** : la stratégie « vengeur » de référence et l'indicateur de « trahison gratuite » simplifient des comportements plus nuancés. La fidélité au profil dépend de ces définitions.
- **Des durées différentes** : 200 tours en phase A, 50 en phases B et C. Le classement commun ne compare donc que les 50 premiers tours.
- **Une graine liée au modèle** : la graine de Random est tirée du `game_id`, qui contient le nom du modèle. Avec un second modèle, Random jouerait une autre suite de coups, et les deux modèles ne seraient pas comparés face à exactement le même adversaire. Sans effet ici (un seul modèle) ; corriger le code imposerait de rejouer la phase B.

## État du projet

Le projet est terminé : phases A, B (prompts v1 et v2) et C, pipeline complet bronze → silver → gold, 60 étapes dbt au vert (9 modèles, 51 tests), tableau de bord Streamlit (8 onglets, 17 graphiques commentés) et page « Ingénierie des données ».

Pistes non explorées :
- D'autres modèles locaux (par exemple Bonsai 27B), pour séparer l'effet du modèle de celui du prompt.
- Le biais de libellé : `C`/`D` contre « coopérer/trahir » contre `A`/`B`, et l'ordre des options.
