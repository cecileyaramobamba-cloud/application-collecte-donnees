import sqlite3
import pandas as pd
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DB_PATH = ROOT / "database" / "collection.db"

# une table par source (données complètes issues de data/nettoyees)
TABLES = {
    "books": "books_nettoyees.csv",
    "dakar_auto": "dakar_auto_nettoyees.csv",
    "gaaraas": "gaaraas_nettoyees.csv",
}


def charger_csv(table, csv_path):
    """Charge n'importe quel CSV dans une table SQL (remplace l'ancienne)."""
    df = pd.read_csv(csv_path)
    with sqlite3.connect(DB_PATH) as conn:
        df.to_sql(table, conn, if_exists="replace", index=False)
    return len(df)


def charger_table(table):
    """Charge le CSV nettoyé complet de la source dans sa table SQL."""
    csv = ROOT / "data" / "nettoyees" / TABLES[table]
    return charger_csv(table, csv)


def lire_table(table):
    with sqlite3.connect(DB_PATH) as conn:
        return pd.read_sql(f"SELECT * FROM {table}", conn)


def tables_existantes():
    with sqlite3.connect(DB_PATH) as conn:
        r = conn.execute("SELECT name FROM sqlite_master WHERE type='table'").fetchall()
    return [x[0] for x in r]


if __name__ == "__main__":
    for t in TABLES:
        try:
            print(t, ":", charger_table(t), "lignes")
        except FileNotFoundError:
            print(t, ": CSV nettoyé introuvable")