from fastapi import FastAPI, HTTPException
import duckdb

app = FastAPI(title="Job Market API", version="1.0")
DB_PATH = "data/jobs_warehouse.duckdb"

def get_conn():
    return duckdb.connect(DB_PATH, read_only=True)

@app.get("/")
def root():
    return {"name": "Job Market API", "version": "1.0", "endpoints": 8}

@app.get("/jobs")
def get_jobs(limit: int = 20):
    conn = get_conn()
    result = conn.execute(f"SELECT id, title, company, location, salary_avg, search_query FROM jobs LIMIT {limit}").df()
    conn.close()
    return result.to_dict(orient="records")

@app.get("/jobs/{job_id}")
def get_job(job_id: str):
    conn = get_conn()
    result = conn.execute("SELECT * FROM jobs WHERE id = ?", [job_id]).df()
    conn.close()
    if result.empty:
        raise HTTPException(status_code=404, detail="Job not found")
    return result.to_dict(orient="records")[0]

@app.get("/analytics/summary")
def summary():
    conn = get_conn()
    result = conn.execute("SELECT * FROM summary_by_query").df()
    conn.close()
    return result.to_dict(orient="records")

@app.get("/analytics/by-location")
def by_location():
    conn = get_conn()
    result = conn.execute("SELECT * FROM summary_by_location").df()
    conn.close()
    return result.to_dict(orient="records")

@app.get("/analytics/top-companies")
def top_companies():
    conn = get_conn()
    result = conn.execute("SELECT * FROM top_companies").df()
    conn.close()
    return result.to_dict(orient="records")

@app.get("/analytics/salary-by-contract")
def salary_by_contract():
    conn = get_conn()
    result = conn.execute("SELECT * FROM salary_by_contract").df()
    conn.close()
    return result.to_dict(orient="records")

@app.get("/jobs/search/{keyword}")
def search_jobs(keyword: str):
    conn = get_conn()
    result = conn.execute(
        "SELECT id, title, company, location, salary_avg FROM jobs WHERE LOWER(title) LIKE ?",
        [f"%{keyword.lower()}%"]
    ).df()
    conn.close()
    return result.to_dict(orient="records")