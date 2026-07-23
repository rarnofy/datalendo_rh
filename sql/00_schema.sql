-- ============================================================
-- Projet RH Analytics - DataLendo
-- Script 00 : creation du schema (SQLite)
-- ============================================================

DROP TABLE IF EXISTS employes;
DROP TABLE IF EXISTS departements;
DROP TABLE IF EXISTS performances;
DROP TABLE IF EXISTS turnover;

CREATE TABLE departements (
    id_departement   INTEGER PRIMARY KEY,
    nom_departement  TEXT NOT NULL,
    manager          TEXT,
    budget           INTEGER
);

CREATE TABLE employes (
    id_employe       INTEGER PRIMARY KEY,
    nom              TEXT,
    prenom           TEXT,
    poste            TEXT,
    departement_id   INTEGER REFERENCES departements(id_departement),
    date_embauche    DATE NOT NULL,
    date_depart      DATE,              -- NULL = employe actif
    salaire          INTEGER
);

CREATE TABLE performances (
    id_performance      INTEGER PRIMARY KEY,
    id_employe          INTEGER REFERENCES employes(id_employe),
    date_evaluation     DATE,
    score               INTEGER,        -- 0-100
    objectifs_atteints  TEXT            -- 'True' / 'False'
);

CREATE TABLE turnover (
    id_depart      INTEGER PRIMARY KEY,
    id_employe     INTEGER REFERENCES employes(id_employe),
    date_depart    DATE,
    type_depart    TEXT,   -- 'volontaire' / 'involontaire'
    anciennete     INTEGER -- en annees, au moment du depart
);

CREATE INDEX idx_employes_dept   ON employes(departement_id);
CREATE INDEX idx_perf_employe    ON performances(id_employe);
CREATE INDEX idx_turnover_employe ON turnover(id_employe);
