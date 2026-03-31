import sys
import os
import logging
from datetime import datetime

sys.path.append(os.path.join(os.path.dirname(__file__), 'src'))

from src.extract import extract
from src.transform import transform
from src.load import load
from src.warehouse import create_views
from alerts import save_pipeline_run, save_top_jobs

logging.basicConfig(
    filename="logs/pipeline.log",
    level=logging.INFO,
    format="%(asctime)s — %(levelname)s — %(message)s"
)

def run_pipeline():
    print(f"\n[{datetime.now().strftime('%H:%M:%S')}] Pipeline iniciado")
    logging.info("Pipeline iniciado")

    try:
        raw = extract()
        print(f"Extraidos: {len(raw)} jobs")

        df = transform(raw)
        print(f"Transformados: {df.shape[0]} registros")

        load(df)
        create_views()

        # Guardar stats en MongoDB
        stats = {
            "total_jobs":     len(df),
            "jobs_by_market": df.groupby("search_location").size().to_dict(),
            "jobs_by_role":   df.groupby("search_query").size().to_dict(),
            "avg_salary":     round(df["salary_avg"].mean(), 2) if df["salary_avg"].notna().any() else 0,
            "status":         "success"
        }
        save_pipeline_run(stats)

        # Guardar top 20 jobs con salario en MongoDB
        top = df[df["salary_avg"].notna()].sort_values("salary_avg", ascending=False).head(20)
        save_top_jobs(top)

        print(f"[{datetime.now().strftime('%H:%M:%S')}] Pipeline completado")
        logging.info("Pipeline completado")

    except Exception as e:
        logging.error(f"Pipeline error: {e}")
        save_pipeline_run({"status": "error", "error": str(e)})
        raise

if __name__ == "__main__":
    run_pipeline()