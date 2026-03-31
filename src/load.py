import duckdb
import pandas as pd
import logging
import os

DB_PATH = "data/jobs_warehouse.duckdb"

def load(df: pd.DataFrame):
    if df.empty:
        logging.warning("DataFrame vacio, nada que cargar")
        return

    os.makedirs("data", exist_ok=True)
    conn = duckdb.connect(DB_PATH)

    # Asegurar tipos correctos en el DataFrame antes de insertar
    df = df.astype({
        "id":               "str",
        "title":            "str",
        "company":          "str",
        "location":         "str",
        "country":          "str",
        "contract_type":    "str",
        "category":         "str",
        "description":      "str",
        "search_query":     "str",
        "search_location":  "str",
        "created":          "str",
        "extracted_at":     "str",
    })
    df["salary_min"] = pd.to_numeric(df["salary_min"], errors="coerce")
    df["salary_max"] = pd.to_numeric(df["salary_max"], errors="coerce")
    df["salary_avg"] = pd.to_numeric(df["salary_avg"], errors="coerce")

    conn.execute("DROP TABLE IF EXISTS jobs")
    conn.execute("""
        CREATE TABLE jobs AS SELECT * FROM df
    """)

    total = conn.execute("SELECT COUNT(*) FROM jobs").fetchone()[0]
    print(f"Registros en warehouse: {total}")
    conn.close()
    
if __name__ == "__main__":
    from extract import extract
    from transform import transform
    raw = extract()
    df = transform(raw)
    load(df)