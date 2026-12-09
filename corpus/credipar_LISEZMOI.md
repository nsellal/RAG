# Crédipar – Jeu de données sources (phase 1 : France, Espagne, Italie)

Données **fictives** générées pour le prototype du système de pilotage commun. Échelle réduite (quelques concessions par pays), mais structure, formats et pièges réalistes. Extraction au **23/10/2026** (données attendues en J+1, donc jusqu'au 22/10/2026).

RGPD : aucun nom, aucune date de naissance, aucune adresse. `id_client` est un identifiant pseudonymisé (hachage) commun à un même client au sein d'une filiale.

## Les 4 familles de sources par filiale

| Famille | Système d'origine | FR | ES | IT | Granularité |
|---|---|---|---|---|---|
| Contrats | Front office (ventes) | FR_contrats | ES_contratos | IT_contratti | 1 ligne = 1 contrat ou avenant, depuis 01/2023 |
| Portefeuille | Back office (recouvrement) | FR_portefeuille_mensuel | ES_cartera_mensual | IT_portafoglio_mensile | 1 ligne = 1 contrat actif à fin de mois, 01/2025 → 09/2026 |
| Ventes véhicules | CRM / ERP concessions | FR_ventes_vehicules | ES_ventas_vehiculos | IT_vendite_veicoli | jour × concession × marque × type, depuis 01/2025 |
| Comptabilité | Comptabilité filiale | FR_comptabilite_mensuelle | ES_contabilidad_mensual | IT_contabilita_mensile | mois, 01/2025 → dernière clôture |

## Formats techniques (premier chantier d'intégration)

| | France | Espagne | Italie |
|---|---|---|---|
| Séparateur | `;` | `,` | `\|` |
| Décimale | virgule | point | virgule |
| Encodage | **Windows-1252** | UTF-8 | UTF-8 |
| Dates | JJ/MM/AAAA | AAAA-MM-JJ | AAAAMMJJ (compta : MM/AAAA) |
| Langue des colonnes | français | espagnol | italien |
| Code concession | C001… | CON-001… | IT_TO_01… |

## Correspondance des valeurs métier

| Notion groupe | France | Espagne | Italie |
|---|---|---|---|
| Crédit classique | CREDIT_CLASSIQUE | PRESTAMO | FINANZIAMENTO |
| Location avec option d'achat | LOA | LEASING | LEASING |
| Location longue durée | LLD | RENTING | NOLEGGIO |
| Financement stock concessionnaire | FIN_STOCK | (absent des contrats) | PLAFOND_STOCK |
| Contrat signé | SIGNE | FIRMADO | FIRMATO |
| Rétractation | RETRACTE | DESISTIDO | RECESSO |
| Avenant (ligne en plus, suffixe -AV1 / -M1 / -V1) | AVENANT | MODIFICADO | VARIAZIONE |
| Véhicule neuf / occasion | VN / VO | NUEVO / USADO | NUOVO / USATO |

## Écarts de définition entre filiales (à arbitrer par le métier)

1. **Date de production** : la France et l'Italie comptent une vente à la date de signature ; l'Espagne la compte localement à la `fecha_entrega` (livraison).
2. **Seuil d'impayé** : France = dès 1 jour de retard (`IMPAYE`) ; Espagne = `IMPAGADO` seulement à partir de 30 jours (mais `importe_vencido` contient tout le montant échu) ; Italie = `INSOLUTO` à partir de 2 échéances impayées (`rate_insolute ≥ 2`).
3. **Définition de l'encours** : France et Italie = capital restant dû ; Espagne = `saldo_vivo` = capital **+ intérêts courus** (colonne `intereses_devengados` fournie pour le retraitement).
4. **Ventes de véhicules** : la France ne remonte que les ventes aux clients finaux ; l'Espagne inclut les `AUTOMATRICULACION` (auto-immatriculations des concessionnaires) ; l'Italie inclut les `KM0`.
5. **Stock concessionnaires** : présent dans les contrats FR et IT, et dans la compta FR (`STOCK_CONCESSIONNAIRES`), IT (`WHOLESALE`) et ES (compte 7010 non séparé). Le dictionnaire des indicateurs l'exclut.
6. **Comptabilité** : France en format large en euros, avec dotations et reprises séparées ; Espagne en format long (plan de comptes) en **milliers d'euros** ; Italie en format large en euros, avec `accantonamenti_netti` déjà nets (dotations − reprises).
7. **Rétractations et avenants** : présents dans les trois fichiers contrats ; le dictionnaire les exclut du nombre de ventes.

## Anomalies de qualité volontairement présentes

| Filiale | Anomalie | Volume approx. |
|---|---|---|
| FR | `code_concession` = C999, inconnu du référentiel | 12 lignes |
| FR | `montant_finance` = 0 | 6 lignes |
| ES | `fecha_entrega` antérieure à `fecha_firma` sur des contrats FIRMADO (normal pour les MODIFICADO) | une quinzaine |
| ES | Fraîcheur : dernière donnée au 21/10/2026 (J+2 au lieu de J+1) | — |
| IT | Lignes de contrats en double exact | 46 lignes |
| IT | `importo_finanziato` vide | 28 lignes |
| IT | Marques mal orthographiées (FIAT, "Fiat " avec espace, Alfa-Romeo, Citroën…) | environ 350 lignes |
| IT | Comptabilité de septembre 2026 pas encore clôturée | 1 mois manquant |

## Lien avec le dictionnaire des 6 indicateurs

| Indicateur | Fichiers nécessaires |
|---|---|
| Nombre de ventes | Contrats |
| Part des ventes financées par Crédipar | Contrats + Ventes véhicules |
| Taux d'impayé | Portefeuille |
| Coût du risque | Comptabilité |
| Nombre de contrats en cours | Portefeuille (ou Contrats) |
| Marge sur les ventes en cours | Comptabilité + Portefeuille (encours) |
