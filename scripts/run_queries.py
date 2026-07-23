"""
Execute sql/01_vues_derivees.sql puis sql/02_questions_business.sql
contre datalendo_rh.db, et exporte chaque resultat en CSV dans output/.

Usage : python scripts/run_queries.py
"""
import csv
import re
import sqlite3
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SQL_DIR = ROOT / "sql"
OUT_DIR = ROOT / "output"
DB_PATH = ROOT / "datalendo_rh.db"

OUT_DIR.mkdir(exist_ok=True)


def run_setup(conn):
    script = (SQL_DIR / "01_vues_derivees.sql").read_text(encoding="utf-8")
    conn.executescript(script)
    conn.commit()


def split_questions(sql_text):
    """Decoupe le fichier en blocs par marqueur '-- Qn:' """
    parts = re.split(r"(?m)^-- (Q\d+[a-z]?):", sql_text)
    blocks = {}
    # parts[0] is header/preamble before first Q marker
    for i in range(1, len(parts), 2):
        label = parts[i]
        body = parts[i + 1]
        # la 1ere ligne du body est la fin du commentaire "-- Qn: <texte>"
        nl = body.find("\n")
        body = body[nl + 1:] if nl != -1 else ""
        blocks[label] = body
    return blocks


def statements_in(body):
    # retire les lignes de commentaire pures, garde le SQL
    lines = []
    for line in body.splitlines():
        stripped = line.strip()
        if stripped.startswith("--"):
            continue
        lines.append(line)
    text = "\n".join(lines)
    stmts = [s.strip() for s in text.split(";") if s.strip()]
    return stmts


def main():
    conn = sqlite3.connect(DB_PATH)
    run_setup(conn)

    sql_text = (SQL_DIR / "02_questions_business.sql").read_text(encoding="utf-8")
    blocks = split_questions(sql_text)

    for label, body in blocks.items():
        stmts = statements_in(body)
        for idx, stmt in enumerate(stmts):
            suffix = "" if len(stmts) == 1 else chr(ord("a") + idx)
            cur = conn.execute(stmt)
            cols = [d[0] for d in cur.description]
            rows = cur.fetchall()
            out_name = f"{label.lower()}{suffix}.csv"
            with open(OUT_DIR / out_name, "w", newline="", encoding="utf-8") as f:
                w = csv.writer(f)
                w.writerow(cols)
                w.writerows(rows)
            print(f"{label}{suffix} -> {out_name} ({len(rows)} lignes)")

    conn.close()


if __name__ == "__main__":
    main()
