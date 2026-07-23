-- ============================================================
-- Projet RH Analytics - DataLendo
-- Script 01 : vues derivees (nettoyage + colonnes calculees)
--
-- Hypotheses retenues (voir README.md "Hypotheses" pour le detail) :
--   - Date de reference "aujourd'hui" = CURRENT_DATE (date systeme).
--   - Un employe est considere ACTIF si date_depart IS NULL
--     OU date_depart > CURRENT_DATE (cf. anomalie de donnees : ~18%
--     des dates de depart sont posterieures a aujourd'hui).
--   - Une evaluation de performance n'est valide que si elle tombe
--     entre la date d'embauche et la date de depart de l'employe
--     (19% des lignes de "performances" sont hors de cette fenetre :
--     probable artefact de generation de donnees).
-- ============================================================

DROP VIEW IF EXISTS performances_valides;
DROP VIEW IF EXISTS employes_enrichis;

-- ------------------------------------------------------------
-- Vue 1 : performances_valides
-- Ne garde que les evaluations survenues pendant la periode
-- d'emploi reelle du salarie.
-- ------------------------------------------------------------
CREATE VIEW performances_valides AS
SELECT p.*
FROM performances p
JOIN employes e ON e.id_employe = p.id_employe
WHERE p.date_evaluation >= e.date_embauche
  AND (e.date_depart IS NULL OR p.date_evaluation <= e.date_depart);

-- ------------------------------------------------------------
-- Vue 2 : employes_enrichis (dataset enrichi demande en livrable)
-- Ajoute : statut, anciennete, score moyen, categorie de
-- performance, cohorte d'embauche.
-- ------------------------------------------------------------
CREATE VIEW employes_enrichis AS
WITH emp_perf AS (
    SELECT id_employe,
           ROUND(AVG(score), 1) AS score_moyen,
           COUNT(*)             AS nb_evaluations_valides
    FROM performances_valides
    GROUP BY id_employe
)
SELECT
    e.id_employe,
    e.nom,
    e.prenom,
    e.poste,
    d.nom_departement,
    e.date_embauche,
    e.date_depart,
    e.salaire,

    -- statut actif : voir hypothese en tete de fichier
    CASE WHEN e.date_depart IS NULL OR e.date_depart > CURRENT_DATE
         THEN 'actif' ELSE 'parti' END AS statut,

    -- anciennete en annees (a la date de depart si parti, sinon aujourd'hui)
    ROUND(
        (julianday(CASE WHEN e.date_depart IS NULL OR e.date_depart > CURRENT_DATE
                        THEN CURRENT_DATE ELSE e.date_depart END)
         - julianday(e.date_embauche)) / 365.25
    , 1) AS anciennete_annees,

    -- cohorte d'embauche = annee d'entree
    strftime('%Y', e.date_embauche) AS cohorte_embauche,

    ep.score_moyen,
    COALESCE(ep.nb_evaluations_valides, 0) AS nb_evaluations_valides,

    -- categorie de performance (seuils = quartiles observes, cf. README)
    CASE
        WHEN ep.score_moyen IS NULL THEN 'non_evalue'
        WHEN ep.score_moyen < 70   THEN 'faible'
        WHEN ep.score_moyen <= 80  THEN 'moyen'
        ELSE 'eleve'
    END AS categorie_performance

FROM employes e
JOIN departements d ON d.id_departement = e.departement_id
LEFT JOIN emp_perf ep ON ep.id_employe = e.id_employe;
