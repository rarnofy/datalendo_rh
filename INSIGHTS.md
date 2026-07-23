# Analyse RH DataLendo — Synthèse & Recommandations

*Analyste : SQL Analytics — Service RH*
*Date de l'analyse : 23 juillet 2026*
*Périmètre : 1 500 employés, 10 départements, 18 000 évaluations trimestrielles (2022-2024), 200 départs enregistrés*

---

## 1. Effectifs actifs

**1 336 employés actifs** sur les 1 500 jamais enregistrés dans le système (soit 89 %).

> Hypothèse : un employé est considéré actif si `date_depart` est vide ou postérieure à la date du jour (voir [Limites des données](#limites-des-données-et-hypothèses)).

## 2. Départs sur les 12 derniers mois

**24 départs** enregistrés entre le 23/07/2025 et le 23/07/2026.

## 3. Turnover par département

| Rang | Département | Effectif historique | Départs | Taux de turnover |
|---|---|---|---|---|
| 1 | Opérations | 150 | 21 | **14,0 %** |
| 2 | Direction Générale | 130 | 18 | 13,8 % |
| 3 | Juridique | 161 | 20 | 12,4 % |
| 4 | Data & Analytics | 152 | 18 | 11,8 % |
| 5 | Informatique | 159 | 18 | 11,3 % |
| 6 | Marketing | 150 | 15 | 10,0 % |
| 7 | Service Client | 136 | 13 | 9,6 % |
| 8 | Ventes | 159 | 15 | 9,4 % |
| 9 | Finance | 139 | 13 | 9,4 % |
| 10 | Ressources Humaines | 164 | 13 | **7,9 %** |

**Opérations** et la **Direction Générale** concentrent le turnover le plus élevé (~14 %), contre moins de 8 % pour les RH.

## 4. Salaire moyen par département (employés actifs)

| Département | Effectif | Salaire moyen | Min | Max |
|---|---|---|---|---|
| Direction Générale | 112 | **3 099** | 811 | 4 980 |
| Finance | 126 | 3 096 | 915 | 4 935 |
| Service Client | 123 | 3 046 | 871 | 4 938 |
| Juridique | 141 | 2 985 | 875 | 4 988 |
| Informatique | 141 | 2 963 | 802 | 4 999 |
| Ventes | 144 | 2 929 | 818 | 4 980 |
| Ressources Humaines | 151 | 2 884 | 926 | 4 982 |
| Data & Analytics | 134 | 2 740 | 834 | 4 998 |
| Opérations | 129 | 2 738 | 816 | 4 931 |
| Marketing | 135 | **2 725** | 818 | 4 906 |

Écart de **374 (~14 %)** entre le département le mieux payé (Direction Générale) et le moins bien payé (Marketing). La dispersion interne (min/max) est très large dans tous les départements, ce qui suggère une forte hétérogénéité des niveaux de poste/ancienneté à l'intérieur de chaque département plutôt que des grilles salariales strictes.

## 5. Ancienneté > 5 ans

**658 employés actifs sur 1 336 (49 %)** ont plus de 5 ans d'ancienneté (liste complète : `output/q5.csv`). Près d'un employé actif sur deux est un salarié expérimenté — un socle de compétences important à sécuriser (voir recommandations).

## 6. Performance moyenne trimestrielle par département

Classement global (moyenne des 12 trimestres, sur les évaluations valides) :

| Rang | Département | Score moyen /100 |
|---|---|---|
| 1 | Opérations | 75,0 |
| 2 | Service Client | 74,9 |
| 3 | Finance | 74,8 |
| 4 | Data & Analytics | 74,7 |
| 5 | Ressources Humaines | 74,5 |
| 6 | Juridique | 74,3 |
| 7 | Informatique | 74,3 |
| 8 | Ventes | 74,2 |
| 9 | Direction Générale | 74,2 |
| 10 | Marketing | 73,8 |

Les écarts entre départements sont **faibles (1,2 point entre le 1er et le dernier)** : la performance est globalement homogène à l'échelle de l'entreprise. Le détail trimestre par trimestre est disponible dans `output/q6a.csv`.

## 7. Top 10 employés — 3 derniers trimestres (2024-04 à 2024-10)

| Employé | Département | Score moyen |
|---|---|---|
| Nom_1156 | Ressources Humaines | 97,3 |
| Nom_1009 | Data & Analytics | 96,0 |
| Nom_536 | Ventes | 95,0 |
| Nom_424 | Opérations | 95,0 |
| Nom_1366 | Opérations | 94,7 |
| Nom_852 | Marketing | 94,7 |
| Nom_549 | Ventes | 94,7 |
| Nom_1490 | Marketing | 94,3 |
| Nom_1466 | Direction Générale | 94,0 |
| Nom_1137 | Direction Générale | 94,0 |

## 8. Employés les moins performants (actifs)

| Employé | Département | Score moyen |
|---|---|---|
| Nom_1427 | Finance | 58,3 |
| Nom_966 | Service Client | 59,8 |
| Nom_689 | Direction Générale | 60,8 |
| Nom_1445 | Ventes | 61,3 |
| Nom_95 | Data & Analytics | 62,0 |
| Nom_389 | Informatique | 62,2 |
| Nom_100 | Informatique | 62,3 |
| Nom_1141 | Direction Générale | 62,4 |
| Nom_582 | Informatique | 62,5 |
| Nom_1171 | Juridique | 62,8 |

Ces 10 employés sont répartis sur 7 départements différents — pas de concentration sur un seul service, ce qui oriente vers un accompagnement individuel plutôt qu'un plan d'action département par département.

## 9. Rétention moyenne par cohorte d'embauche

| Cohorte | Effectif | Actifs | Taux de rétention |
|---|---|---|---|
| 2019 | 280 | 245 | 87,5 % |
| 2020 | 288 | 246 | 85,4 % |
| 2021 | 331 | 296 | 89,4 % |
| 2022 | 317 | 281 | 88,6 % |
| 2023 | 284 | 268 | **94,4 %** |

La rétention est bonne et stable (85-94 %), avec une nette amélioration sur la cohorte 2023 — probablement encore trop récente pour avoir eu le temps de partir, à surveiller sur les prochains trimestres plutôt qu'à interpréter comme un progrès RH confirmé.

## 10. Départements qui recrutent le plus

| Département | Recrutements totaux (2019-2023) | Moyenne / an |
|---|---|---|
| Ressources Humaines | 164 | 32,8 |
| Juridique | 161 | 32,2 |
| Ventes | 159 | 31,8 |
| Informatique | 159 | 31,8 |
| Data & Analytics | 152 | 30,4 |
| Opérations | 150 | 30,0 |
| Marketing | 150 | 30,0 |
| Finance | 139 | 27,8 |
| Service Client | 136 | 27,2 |
| Direction Générale | 130 | 26,0 |

## 11. Départs volontaires vs involontaires

- **Involontaires : 101 (50,5 %)**
- **Volontaires : 99 (49,5 %)**

Répartition quasiment équilibrée. Un taux de départs involontaires proche de 50 % mérite d'être questionné avec les managers (performance insuffisante ? réorganisations ? fins de période d'essai ?).

## 12. Distribution des postes par ancienneté

| Poste | < 1 an | 1-3 ans | 3-5 ans | 5 ans + | Total |
|---|---|---|---|---|---|
| Finance | 8 | 44 | 131 | 133 | 316 |
| Développeur | 3 | 40 | 132 | 139 | 314 |
| RH | 5 | 41 | 117 | 142 | 305 |
| Analyste | 3 | 38 | 115 | 134 | 290 |
| Manager | 5 | 36 | 117 | 117 | 275 |

Tous les postes affichent une pyramide d'ancienneté similaire, avec une majorité de collaborateurs entre 3 et 5+ ans — cohérent avec la bonne rétention observée en Q9.

## 13. Employés actifs sans feedback en 2024

**0 employé actif** sans évaluation valide en 2024.

> Hypothèse : le dataset de performance s'arrête au T4 2024 ; « cette année » a donc été interprétée comme 2024 (dernière année disponible), la date système (2026) n'ayant aucune évaluation associée. Voir [Limites des données](#limites-des-données-et-hypothèses).

## 14. Segmentation des employés par niveau de performance

| Segment | Effectif | % |
|---|---|---|
| Moyen (70-80) | 1 016 | 67,7 % |
| Faible (< 70) | 257 | 17,1 % |
| Élevé (> 80) | 195 | 13,0 % |
| Non évalué | 32 | 2,1 % |

Près de 7 employés sur 10 sont dans la moyenne. Le segment "faible" (257 personnes, 17 %) représente la population prioritaire pour un plan d'accompagnement RH.

## 15. Tableau résumé des KPIs par département et cohorte

Tableau complet (50 lignes : 10 départements × 5 cohortes) disponible dans `output/q15.csv`, avec pour chaque croisement département/cohorte : effectif, actifs, taux de rétention, salaire moyen, score de performance moyen.

---

## Recommandations RH

1. **Cibler la rétention sur Opérations et la Direction Générale** (turnover 14 % et 13,8 %, les deux plus élevés) : mener des entretiens de départ structurés pour objectiver les causes avant d'étendre les autres actions.
2. **Vérifier l'équilibre volontaire/involontaire (50/50, Q11)** : un taux de départs involontaires aussi élevé questionne soit le processus de recrutement (mauvais matching), soit le pilotage de la performance en cours d'année — à croiser avec le segment "faible performance" (Q14).
3. **Sécuriser les 658 employés à plus de 5 ans d'ancienneté (Q5)** : ce socle (49 % des actifs) concentre la mémoire métier ; prévoir un plan de transmission de compétences et surveiller leur satisfaction pour éviter un décrochage soudain.
4. **Accompagner les 257 employés en catégorie "performance faible" (Q14)**, avec une attention particulière aux 10 scores les plus bas (Q8), répartis sur 7 départements différents — un programme individuel de coaching est plus adapté qu'un plan par département.
5. **Revoir l'équité salariale Marketing / Opérations vs Direction Générale / Finance (Q4)** : l'écart de 14 % entre départements, combiné à une performance moyenne quasi identique (Q6), ne semble pas justifié par la performance.
6. **Suivre la cohorte 2023 (Q9)** dont la rétention (94 %) est la meilleure mais encore jeune : confirmer sur les 2-3 prochains trimestres avant de la présenter comme un succès durable.
7. **Fiabiliser la donnée RH** : corriger les anomalies identifiées ci-dessous (dates de départ futures, évaluations hors période d'emploi) pour fiabiliser les prochains reportings.

---

## Limites des données et hypothèses

Ces points ont été identifiés lors de l'exploration des données et documentés pour transparence (méthodologie complète dans `README.md`) :

- **Dates de départ futures** : 36 des 200 départs enregistrés (18 %) ont une `date_depart` postérieure à la date du jour (jusqu'à 2029). Ces employés ont été traités comme **toujours actifs** dans toutes les analyses (hypothèse la plus prudente), plutôt qu'exclus ou comptés comme partis.
- **Évaluations hors période d'emploi** : 3 430 des 18 000 lignes de `performances` (19 %) correspondent à des dates d'évaluation antérieures à l'embauche ou postérieures au départ de l'employé. Elles ont été **exclues** de toutes les analyses de performance via la vue `performances_valides`.
- **Décalage temporel du dataset** : les évaluations de performance s'arrêtent au T4 2024, alors que la date système est le 23/07/2026. La question « feedback cette année » a donc été calculée sur 2024, dernière année disponible.
- **Salaires** : les montants (800-5000) sont vraisemblablement des unités simplifiées (ex. milliers d'euros) plutôt que des salaires bruts annuels réels ; à confirmer avec la source avant diffusion externe des chiffres.
