# Projet RH Analytics — DataLendo

Analyse SQL des effectifs, de la performance et du turnover pour le service RH de DataLendo, à partir de 4 tables sources (employés, départements, performances, turnover).

## 1. Contenu du dépôt

```
data/                         CSV bruts (source : mail du manager)
  employes.csv
  departements.csv
  performances.csv
  turnover.csv
sql/
  00_schema.sql                Création des 4 tables
  01_vues_derivees.sql         Vues de nettoyage + dataset enrichi
  02_questions_business.sql    Les 15 requêtes business
scripts/
  build_database.py            Construit datalendo_rh.db depuis les CSV + 00_schema.sql
  run_queries.py                Exécute 01 + 02 et exporte chaque résultat en CSV
output/
  employes_enrichi.csv         Dataset enrichi (livrable)
  q1.csv ... q15*.csv           Résultat de chaque question business
datalendo_rh.db                 Base SQLite générée (reproductible, non versionnée si repo public)
INSIGHTS.md / Insights_RH_DataLendo.docx   Synthèse des résultats + recommandations RH
README.md                       Ce fichier
```

## 2. Reproduire l'analyse

Prérequis : Python 3 (aucune dépendance externe, `sqlite3` est dans la bibliothèque standard).

```bash
python scripts/build_database.py   # (re)construit datalendo_rh.db à partir des CSV
python scripts/run_queries.py      # exécute les vues + les 15 requêtes, exporte output/*.csv
```

La base peut aussi être explorée directement avec n'importe quel client SQLite (DB Browser for SQLite, extension VS Code, `sqlite3 datalendo_rh.db`, etc.) en rejouant `sql/00_schema.sql` puis `sql/01_vues_derivees.sql`.

## 3. Tables sources

| Table | Grain | Colonnes clés |
|---|---|---|
| `employes` | 1 ligne / employé | `id_employe`, `poste`, `departement_id`, `date_embauche`, `date_depart` (NULL = actif), `salaire` |
| `departements` | 1 ligne / département | `id_departement`, `nom_departement`, `manager`, `budget` |
| `performances` | 1 ligne / employé / trimestre | `id_employe`, `date_evaluation`, `score` (0-100), `objectifs_atteints` |
| `turnover` | 1 ligne / départ | `id_employe`, `date_depart`, `type_depart` (volontaire/involontaire), `anciennete` |

Volumétrie : 1 500 employés, 10 départements, 18 000 évaluations (12 trimestres, 2022-01-01 → 2024-10-01), 200 départs.

## 4. Transformations et colonnes dérivées

La vue `employes_enrichis` (`sql/01_vues_derivees.sql`) ajoute, pour chaque employé :

- **`statut`** : `actif` / `parti` (voir hypothèse ci-dessous)
- **`anciennete_annees`** : `(date_depart ou aujourd'hui − date_embauche) / 365.25`
- **`cohorte_embauche`** : année de `date_embauche`
- **`score_moyen`** et **`nb_evaluations_valides`** : moyenne des scores de performance **valides** (voir vue `performances_valides`)
- **`categorie_performance`** : `faible` (< 70) / `moyen` (70-80) / `eleve` (> 80) / `non_evalue`, seuils calés sur les quartiles observés (P25 ≈ 71, P75 ≈ 78)

Ce dataset enrichi est exporté dans `output/employes_enrichi.csv`.

## 5. Hypothèses

Ces hypothèses ont été prises après exploration des données (cf. cellules d'analyse ayant servi à les établir) et doivent être validées avec le service RH avant toute diffusion externe des chiffres :

1. **Date de référence "aujourd'hui"** = date système au moment de l'analyse (23/07/2026), utilisée pour tous les calculs relatifs (ancienneté, "12 derniers mois", statut actif).

2. **Un employé est "actif"** si `date_depart` est NULL **ou** si `date_depart` est postérieure à aujourd'hui.
   *Pourquoi cette hypothèse ?* 36 des 200 lignes de `turnover` (18 %) portent une date de départ future (jusqu'à 2029) — un artefact probable de la génération des données. Plutôt que de les exclure, elles ont été traitées comme "l'employé n'est pas encore parti", ce qui est l'interprétation la plus factuelle d'une date dans le futur.

3. **Une évaluation de performance n'est "valide"** que si sa date tombe entre la date d'embauche et la date de départ de l'employé (vue `performances_valides`).
   *Pourquoi ?* 3 430 des 18 000 lignes de `performances` (19 %) référencent des évaluations antérieures à l'embauche ou postérieures au départ — incohérent avec la réalité métier (on n'évalue pas quelqu'un qui n'est pas encore ou plus dans l'entreprise). Toutes les analyses de performance (Q6 à Q8, Q13, Q14, Q15) utilisent cette vue nettoyée plutôt que la table brute.

4. **"Cette année" (Q13, feedback manquant)** = 2024, dernière année disponible dans `performances`. Le dataset de performance ne couvre pas 2025-2026 ; utiliser l'année système (2026) aurait mécaniquement renvoyé "tous les employés actifs" sans valeur analytique.

5. **Salaire moyen par département (Q4)** calculé sur les employés **actifs uniquement** (une entreprise pilote sa masse salariale actuelle, pas historique).

6. **Cohorte d'embauche (Q9, Q10, Q15)** = année civile de `date_embauche`. Les données ne couvrent que les embauches 2019-2023 (5 cohortes).

7. **Turnover par département (Q3)** = nombre de départs déjà survenus (date ≤ aujourd'hui) rapporté à l'effectif total historique du département (actifs + partis), et non au seul effectif actuel — pour ne pas surestimer le taux dans les départements en forte croissance.

## 6. Méthodologie

1. Import brut des 4 CSV dans SQLite sans transformation (`scripts/build_database.py`).
2. Exploration (comptages, min/max de dates, cohérence référentielle `employes` ↔ `turnover`, distribution des scores) pour détecter les anomalies listées ci-dessus.
3. Construction de deux vues de nettoyage/enrichissement (`sql/01_vues_derivees.sql`) : `performances_valides` et `employes_enrichis`.
4. Écriture et exécution des 15 requêtes business (`sql/02_questions_business.sql`), chacune commentée et rattachée à la question du mail du manager.
5. Export de chaque résultat en CSV (`output/`) et rédaction de la synthèse (`INSIGHTS.md` / `Insights_RH_DataLendo.docx`).

## 7. Limites connues (à corriger avec la source de données)

- Dates de départ futures dans `employes`/`turnover` (18 % des départs).
- Évaluations de performance hors période d'emploi réelle (19 % des lignes).
- Pas d'évaluations postérieures à T4 2024.
- Unité des salaires non confirmée (valeurs 800-5000, probablement en milliers).
