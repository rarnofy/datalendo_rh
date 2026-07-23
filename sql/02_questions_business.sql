-- ============================================================
-- Projet RH Analytics - DataLendo
-- Script 02 : les 15 questions business du mail du manager
-- Necessite : 00_schema.sql, 01_vues_derivees.sql deja executes.
-- ============================================================

-- Q1: Combien d'employes sont actuellement actifs ?
SELECT COUNT(*) AS nb_employes_actifs
FROM employes
WHERE date_depart IS NULL OR date_depart > CURRENT_DATE;

-- Q2: Combien de departs avons-nous eu sur les 12 derniers mois ?
SELECT COUNT(*) AS nb_departs_12_mois
FROM turnover
WHERE date_depart BETWEEN date(CURRENT_DATE, '-12 months') AND CURRENT_DATE;

-- Q3: Quels departements ont le turnover le plus eleve ?
SELECT
    d.nom_departement,
    COUNT(DISTINCT e.id_employe) AS effectif_total_historique,
    COUNT(DISTINCT CASE WHEN e.date_depart IS NOT NULL AND e.date_depart <= CURRENT_DATE
                        THEN e.id_employe END) AS nb_departs,
    ROUND(100.0 * COUNT(DISTINCT CASE WHEN e.date_depart IS NOT NULL AND e.date_depart <= CURRENT_DATE
                                      THEN e.id_employe END)
          / COUNT(DISTINCT e.id_employe), 1) AS taux_turnover_pct
FROM employes e
JOIN departements d ON d.id_departement = e.departement_id
GROUP BY d.nom_departement
ORDER BY taux_turnover_pct DESC;

-- Q4: Quel est le salaire moyen par departement ? (employes actifs)
SELECT
    d.nom_departement,
    COUNT(*) AS effectif_actif,
    ROUND(AVG(e.salaire), 0) AS salaire_moyen,
    MIN(e.salaire) AS salaire_min,
    MAX(e.salaire) AS salaire_max
FROM employes e
JOIN departements d ON d.id_departement = e.departement_id
WHERE e.date_depart IS NULL OR e.date_depart > CURRENT_DATE
GROUP BY d.nom_departement
ORDER BY salaire_moyen DESC;

-- Q5: Quels employes ont plus de 5 ans d'anciennete ? (employes actifs)
SELECT
    e.id_employe, e.nom, e.prenom, d.nom_departement, e.poste,
    ROUND((julianday(CURRENT_DATE) - julianday(e.date_embauche)) / 365.25, 1) AS anciennete_annees
FROM employes e
JOIN departements d ON d.id_departement = e.departement_id
WHERE (e.date_depart IS NULL OR e.date_depart > CURRENT_DATE)
  AND (julianday(CURRENT_DATE) - julianday(e.date_embauche)) / 365.25 > 5
ORDER BY anciennete_annees DESC;

-- Q6: Classez les departements par performance moyenne trimestrielle
-- 6a. detail par trimestre
SELECT
    d.nom_departement,
    p.date_evaluation AS trimestre,
    ROUND(AVG(p.score), 1) AS score_moyen_trimestre
FROM performances_valides p
JOIN employes e ON e.id_employe = p.id_employe
JOIN departements d ON d.id_departement = e.departement_id
GROUP BY d.nom_departement, p.date_evaluation
ORDER BY trimestre, score_moyen_trimestre DESC;

-- 6b. classement global (moyenne tous trimestres confondus)
SELECT
    d.nom_departement,
    ROUND(AVG(p.score), 1) AS score_moyen_global,
    RANK() OVER (ORDER BY AVG(p.score) DESC) AS rang
FROM performances_valides p
JOIN employes e ON e.id_employe = p.id_employe
JOIN departements d ON d.id_departement = e.departement_id
GROUP BY d.nom_departement
ORDER BY score_moyen_global DESC;

-- Q7: Identifier les 10 meilleurs employes sur les 3 derniers trimestres
SELECT
    e.id_employe, e.nom, e.prenom, d.nom_departement,
    ROUND(AVG(p.score), 1) AS score_moyen_3_derniers_trimestres
FROM performances_valides p
JOIN employes e ON e.id_employe = p.id_employe
JOIN departements d ON d.id_departement = e.departement_id
WHERE p.date_evaluation IN (
    SELECT DISTINCT date_evaluation FROM performances
    ORDER BY date_evaluation DESC LIMIT 3
)
GROUP BY e.id_employe
HAVING COUNT(*) = 3
ORDER BY score_moyen_3_derniers_trimestres DESC
LIMIT 10;

-- Q8: Identifier les employes les moins performants et leur departement
-- (employes actifs, moyenne sur tout l'historique valide)
SELECT
    e.id_employe, e.nom, e.prenom, d.nom_departement,
    ROUND(AVG(p.score), 1) AS score_moyen
FROM performances_valides p
JOIN employes e ON e.id_employe = p.id_employe
JOIN departements d ON d.id_departement = e.departement_id
WHERE e.date_depart IS NULL OR e.date_depart > CURRENT_DATE
GROUP BY e.id_employe
ORDER BY score_moyen ASC
LIMIT 10;

-- Q9: Calculer la retention moyenne par cohorte d'embauche
SELECT
    strftime('%Y', date_embauche) AS cohorte_embauche,
    COUNT(*) AS effectif_cohorte,
    SUM(CASE WHEN date_depart IS NULL OR date_depart > CURRENT_DATE THEN 1 ELSE 0 END) AS actifs,
    ROUND(100.0 * SUM(CASE WHEN date_depart IS NULL OR date_depart > CURRENT_DATE THEN 1 ELSE 0 END)
          / COUNT(*), 1) AS taux_retention_pct
FROM employes
GROUP BY cohorte_embauche
ORDER BY cohorte_embauche;

-- Q10: Quels departements recrutent le plus souvent ?
SELECT
    d.nom_departement,
    COUNT(*) AS nb_recrutements_total,
    ROUND(COUNT(*) / 5.0, 1) AS recrutements_par_an_moyen  -- 2019-2023 = 5 annees d'embauche dans les donnees
FROM employes e
JOIN departements d ON d.id_departement = e.departement_id
GROUP BY d.nom_departement
ORDER BY nb_recrutements_total DESC;

-- Q11: Quelle proportion des departs est volontaire vs involontaire ?
SELECT
    type_depart,
    COUNT(*) AS nb_departs,
    ROUND(100.0 * COUNT(*) / (SELECT COUNT(*) FROM turnover), 1) AS pct
FROM turnover
GROUP BY type_depart
ORDER BY nb_departs DESC;

-- Q12: Quelle est la distribution des postes par anciennete ?
SELECT
    poste,
    SUM(CASE WHEN anc < 1 THEN 1 ELSE 0 END)               AS moins_1_an,
    SUM(CASE WHEN anc >= 1 AND anc < 3 THEN 1 ELSE 0 END)  AS entre_1_et_3_ans,
    SUM(CASE WHEN anc >= 3 AND anc < 5 THEN 1 ELSE 0 END)  AS entre_3_et_5_ans,
    SUM(CASE WHEN anc >= 5 THEN 1 ELSE 0 END)              AS plus_de_5_ans,
    COUNT(*) AS total
FROM (
    SELECT
        poste,
        (julianday(CASE WHEN date_depart IS NULL OR date_depart > CURRENT_DATE
                        THEN CURRENT_DATE ELSE date_depart END)
         - julianday(date_embauche)) / 365.25 AS anc
    FROM employes
)
GROUP BY poste
ORDER BY total DESC;

-- Q13: Quels employes n'ont pas encore recu de feedback cette annee ?
-- Hypothese : "cette annee" = derniere annee disponible dans les donnees
-- de performance (2024), le dataset ne couvrant pas 2025-2026 (cf README).
SELECT
    e.id_employe, e.nom, e.prenom, d.nom_departement
FROM employes e
JOIN departements d ON d.id_departement = e.departement_id
WHERE (e.date_depart IS NULL OR e.date_depart > CURRENT_DATE)
  AND NOT EXISTS (
      SELECT 1 FROM performances_valides p
      WHERE p.id_employe = e.id_employe
        AND strftime('%Y', p.date_evaluation) = '2024'
  );

-- Q14: Segmentez les employes par niveau de performance (faible/moyen/eleve)
SELECT
    categorie_performance,
    COUNT(*) AS nb_employes,
    ROUND(100.0 * COUNT(*) / (SELECT COUNT(*) FROM employes_enrichis), 1) AS pct
FROM employes_enrichis
GROUP BY categorie_performance
ORDER BY nb_employes DESC;

-- Q15: Tableau resume des KPIs par departement et par cohorte d'embauche
SELECT
    nom_departement,
    cohorte_embauche,
    COUNT(*) AS effectif,
    SUM(CASE WHEN statut = 'actif' THEN 1 ELSE 0 END) AS actifs,
    ROUND(100.0 * SUM(CASE WHEN statut = 'actif' THEN 1 ELSE 0 END) / COUNT(*), 1) AS taux_retention_pct,
    ROUND(AVG(salaire), 0) AS salaire_moyen,
    ROUND(AVG(score_moyen), 1) AS score_moyen_perf
FROM employes_enrichis
GROUP BY nom_departement, cohorte_embauche
ORDER BY nom_departement, cohorte_embauche;
