import pandas as pd
import os
import logging
from datetime import datetime

def transform(raw_jobs: list) -> pd.DataFrame:
    if not raw_jobs:
        logging.warning("No hay datos para transformar")
        return pd.DataFrame()

    rows = []
    for job in raw_jobs:
        rows.append({
            "id":             job.get("id", ""),
            "title":          job.get("title", ""),
            "company":        job.get("company", {}).get("display_name", ""),
            "location":       job.get("location", {}).get("display_name", ""),
            "country":        job.get("location", {}).get("area", [""])[0],
            "salary_min":     job.get("salary_min", None),
            "salary_max":     job.get("salary_max", None),
            "contract_type":  job.get("contract_type", ""),
            "category":       job.get("category", {}).get("label", ""),
            "description":    job.get("description", "")[:500],
            "search_query":   job.get("search_query", ""),
            "search_location":job.get("search_location", ""),
            "created":        job.get("created", ""),
            "extracted_at":   datetime.now().isoformat(),
        })

    df = pd.DataFrame(rows)

    # Limpiar
    df = df.drop_duplicates(subset=["id"])
    df = df.dropna(subset=["title", "company"])
    df["salary_min"] = pd.to_numeric(df["salary_min"], errors="coerce")
    df["salary_max"] = pd.to_numeric(df["salary_max"], errors="coerce")
    df["salary_avg"] = (df["salary_min"] + df["salary_max"]) / 2

    # Guardar en Data Lake como Parquet
    os.makedirs("data/raw", exist_ok=True)
    filename = f"data/raw/jobs_{datetime.now().strftime('%Y%m%d_%H%M%S')}.parquet"
    df.to_parquet(filename, index=False)
    logging.info(f"Guardado Data Lake: {filename} — {len(df)} registros")

    return df

if __name__ == "__main__":
    from extract import extract
    raw = extract()
    df = transform(raw)
    print(df.shape)
    print(df[["title", "company", "salary_avg", "location"]].head(10))