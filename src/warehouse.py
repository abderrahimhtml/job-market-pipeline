import duckdb
import pandas as pd

DB_PATH = "data/jobs_warehouse.duckdb"

def create_views():
    conn = duckdb.connect(DB_PATH)

    # Vista 1 — resumen por tecnología buscada
    conn.execute("""
        CREATE OR REPLACE VIEW summary_by_query AS
        SELECT
            search_query,
            COUNT(*)                        AS total_jobs,
            ROUND(AVG(salary_avg), 0)       AS avg_salary,
            ROUND(MAX(salary_max), 0)       AS max_salary,
            ROUND(MIN(salary_min), 0)       AS min_salary
        FROM jobs
        WHERE salary_avg IS NOT NULL
        GROUP BY search_query
        ORDER BY avg_salary DESC
    """)

    # Vista 2 — resumen por ubicación
    conn.execute("""
        CREATE OR REPLACE VIEW summary_by_location AS
        SELECT
            search_location,
            COUNT(*)                        AS total_jobs,
            ROUND(AVG(salary_avg), 0)       AS avg_salary
        FROM jobs
        WHERE salary_avg IS NOT NULL
        GROUP BY search_location
        ORDER BY total_jobs DESC
    """)

    # Vista 3 — top empresas con más ofertas
    conn.execute("""
        CREATE OR REPLACE VIEW top_companies AS
        SELECT
            company,
            COUNT(*)                        AS total_jobs,
            ROUND(AVG(salary_avg), 0)       AS avg_salary
        FROM jobs
        WHERE company != ''
        GROUP BY company
        ORDER BY total_jobs DESC
        LIMIT 20
    """)

    # Vista 4 — salarios por tipo de contrato
    conn.execute("""
        CREATE OR REPLACE VIEW salary_by_contract AS
        SELECT
            contract_type,
            COUNT(*)                        AS total_jobs,
            ROUND(AVG(salary_avg), 0)       AS avg_salary
        FROM jobs
        WHERE salary_avg IS NOT NULL AND contract_type != ''
        GROUP BY contract_type
        ORDER BY avg_salary DESC
    """)

    print("Vistas creadas:")
    for view in ["summary_by_query", "summary_by_location", "top_companies", "salary_by_contract"]:
        df = conn.execute(f"SELECT * FROM {view}").df()
        print(f"\n--- {view} ---")
        print(df)

    conn.close()

if __name__ == "__main__":
    create_views()