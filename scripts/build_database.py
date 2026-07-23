"""
Construit la base SQLite datalendo_rh.db a partir des CSV bruts
et du schema sql/00_schema.sql.

Usage : python scripts/build_database.py
"""
import csv
import sqlite3
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DATA_DIR = ROOT / "data"
SQL_DIR = ROOT / "sql"
DB_PATH = ROOT / "datalendo_rh.db"


def load_csv(cursor, table, csv_path, columns):
    with open(csv_path, encoding="utf-8-sig", newline="") as f:
        reader = csv.DictReader(f)
        rows = []
        for row in reader:
            rows.append(tuple(row[c] if row[c] != "" else None for c in columns))
    placeholders = ",".join(["?"] * len(columns))
    cursor.executemany(
        f"INSERT INTO {table} ({','.join(columns)}) VALUES ({placeholders})", rows
    )
    return len(rows)


def main():
    if DB_PATH.exists():
        DB_PATH.unlink()

    conn = sqlite3.connect(DB_PATH)
    cur = conn.cursor()

    schema = (SQL_DIR / "00_schema.sql").read_text(encoding="utf-8")
    cur.executescript(schema)

    n = load_csv(
        cur, "departements", DATA_DIR / "departements.csv",
        ["id_departement", "nom_departement", "manager", "budget"],
    )
    print(f"departements : {n} lignes")

    n = load_csv(
        cur, "employes", DATA_DIR / "employes.csv",
        ["id_employe", "nom", "prenom", "poste", "departement_id",
         "date_embauche", "date_depart", "salaire"],
    )
    print(f"employes : {n} lignes")

    n = load_csv(
        cur, "performances", DATA_DIR / "performances.csv",
        ["id_performance", "id_employe", "date_evaluation", "score", "objectifs_atteints"],
    )
    print(f"performances : {n} lignes")

    n = load_csv(
        cur, "turnover", DATA_DIR / "turnover.csv",
        ["id_depart", "id_employe", "date_depart", "type_depart", "anciennete"],
    )
    print(f"turnover : {n} lignes")

    conn.commit()
    conn.close()
    print(f"\nBase creee : {DB_PATH}")


if __name__ == "__main__":
    main()
