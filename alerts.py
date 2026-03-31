from tinydb import TinyDB, Query
from datetime import datetime
import os

DB_PATH = "data/mongo/pipeline_db.json"

def get_db():
    os.makedirs("data/mongo", exist_ok=True)
    return TinyDB(DB_PATH)

def save_pipeline_run(stats: dict):
    db = get_db()
    runs = db.table("pipeline_runs")
    doc = {
        "timestamp":      datetime.now().isoformat(),
        "total_jobs":     stats.get("total_jobs", 0),
        "jobs_by_market": stats.get("jobs_by_market", {}),
        "jobs_by_role":   stats.get("jobs_by_role", {}),
        "avg_salary":     stats.get("avg_salary", 0),
        "status":         stats.get("status", "success"),
        "error":          stats.get("error", None),
    }
    runs.insert(doc)
    print(f"Run guardado: {doc['timestamp']}")

def get_pipeline_history():
    db = get_db()
    return db.table("pipeline_runs").all()

def save_top_jobs(df):
    db = get_db()
    top_jobs = db.table("top_jobs")
    top_jobs.insert_multiple(df.to_dict(orient="records"))
    print(f"Top jobs guardados: {len(df)} registros")

if __name__ == "__main__":
    save_pipeline_run({
        "total_jobs": 100,
        "jobs_by_market": {"london": 50, "berlin": 30},
        "jobs_by_role": {"data engineer": 60},
        "avg_salary": 75000,
        "status": "success"
    })
    history = get_pipeline_history()
    print(f"Runs en historial: {len(history)}")
    print(history[-1])