# 📊 Job Market Analytics Pipeline

![Python](https://img.shields.io/badge/Python-3.13-3776AB?style=flat&logo=python&logoColor=white)
![DuckDB](https://img.shields.io/badge/DuckDB-FFF000?style=flat&logo=duckdb&logoColor=black)
![FastAPI](https://img.shields.io/badge/FastAPI-009688?style=flat&logo=fastapi&logoColor=white)
![Streamlit](https://img.shields.io/badge/Streamlit-FF4B4B?style=flat&logo=streamlit&logoColor=white)
![Parquet](https://img.shields.io/badge/Data_Lake-Parquet-50ABF1?style=flat)
![TinyDB](https://img.shields.io/badge/NoSQL-TinyDB-orange?style=flat)
![Pytest](https://img.shields.io/badge/Tests-11%20passed-brightgreen?style=flat&logo=pytest&logoColor=white)
![Status](https://img.shields.io/badge/Status-Active-success?style=flat)

End-to-end data engineering pipeline that extracts real-time tech job offers across 7 European markets via the Adzuna API, transforms and stores data in a Parquet-based Data Lake and a DuckDB Data Warehouse, tracks pipeline history in TinyDB, exposes insights through a FastAPI REST API, and visualizes salary trends, market demand and top companies in an interactive Streamlit dashboard.

---

## Screenshots

### Interactive Dashboard — Salary & Market Analytics
![Dashboard](docs/screenshots/dashboard_main.png)
> Dark-themed analytics dashboard with KPI cards, salary by role, offers by market, contract type breakdown and top companies hiring.

### Job Explorer with Filters
![Job Explorer](docs/screenshots/dashboard_table.png)
> Real-time filterable table with salary, contract type, role and market filters from the sidebar.

### REST API — Swagger Docs
![API Docs](docs/screenshots/api_docs.png)
> 8 endpoints with auto-generated Swagger UI at `/docs`.

---

## Architecture

```
Adzuna API (7 European markets)
        ↓
   extract.py        ← HTTP requests, raw JSON
        ↓
  transform.py       ← Pandas cleaning & Parquet Data Lake
        ↓
    load.py          ← DuckDB Data Warehouse
        ↓
  warehouse.py       ← Analytics views (salary, market, companies)
        ↓
   alerts.py         ← TinyDB pipeline run history (NoSQL)
        ↓
   api.py            ← FastAPI REST API (8 endpoints)
        ↓
  dashboard.py       ← Streamlit + Plotly (dark theme)
        ↓
  scheduler.py       ← schedule (every 6 hours)
```

---

## Features

- Extracts live job offers for Data Engineer, Data Analyst, Data Scientist and Python Developer roles
- Covers 7 European markets: UK, Germany, Netherlands, France, Spain, Norway, Sweden
- Saves raw data as Parquet files in a local Data Lake (`data/raw/`)
- Loads transformed data into a DuckDB Data Warehouse with 4 analytics views
- Tracks every pipeline run in TinyDB — timestamp, jobs extracted, avg salary, status
- REST API with FastAPI — 8 endpoints including keyword search and analytics
- Interactive dashboard with sidebar filters, KPI cards, 4 charts and job explorer table
- Pipeline run history visualized in the dashboard — jobs per run, salary trend
- 11 automated tests with pytest
- Automated execution every 6 hours via `schedule`

---

## Tech Stack

| Layer | Technology |
|---|---|
| Language | Python 3.13 |
| Extraction | Adzuna API + Requests |
| Transformation | Pandas |
| Data Lake | Parquet files |
| Data Warehouse | DuckDB |
| NoSQL / History | TinyDB |
| Automation | schedule |
| API | FastAPI + Uvicorn |
| Visualization | Streamlit + Plotly |
| Testing | Pytest |

---

## Markets Covered

| Country | Market | Roles |
|---|---|---|
| 🇬🇧 UK | London | Data Engineer, Python Developer |
| 🇩🇪 Germany | Berlin, Munich | Data Engineer, Data Analyst |
| 🇳🇱 Netherlands | Amsterdam | Data Engineer, Python Developer |
| 🇫🇷 France | Paris | Data Engineer, Data Analyst |
| 🇪🇸 Spain | Madrid, Barcelona | Data Engineer, Data Analyst |
| 🇳🇴 Norway | Oslo | Data Engineer |
| 🇸🇪 Sweden | Stockholm | Data Engineer |

---

## Project Structure

```
job-market-pipeline/
├── src/
│   ├── extract.py        # Adzuna API calls — 7 markets
│   ├── transform.py      # Pandas cleaning + Parquet Data Lake
│   ├── load.py           # DuckDB Data Warehouse
│   └── warehouse.py      # Analytics views
├── data/
│   ├── raw/              # Parquet files (Data Lake)
│   ├── mongo/            # TinyDB JSON store
│   └── jobs_warehouse.duckdb
├── logs/
│   └── pipeline.log
├── tests/
│   └── test_pipeline.py  # 11 automated tests
├── alerts.py             # TinyDB pipeline history
├── api.py                # FastAPI REST API
├── dashboard.py          # Streamlit dashboard
├── main.py               # Full pipeline execution
├── scheduler.py          # Automated runs every 6h
├── .env                  # Credentials (not included)
├── requirements.txt
└── README.md
```

---

## Setup

### 1. Clone the repository
```bash
git clone https://github.com/abderrahimhtml/job-market-pipeline
cd job-market-pipeline
```

### 2. Create and activate virtual environment
```bash
python -m venv venv
.\venv\Scripts\activate        # Windows
source venv/bin/activate       # Linux / macOS
```

### 3. Install dependencies
```bash
pip install -r requirements.txt
```

### 4. Configure credentials

Create a `.env` file in the root:
```
ADZUNA_APP_ID=your_app_id
ADZUNA_APP_KEY=your_app_key
```

> Get free API credentials at [developer.adzuna.com](https://developer.adzuna.com)

---

## Usage

### Run the pipeline once
```bash
python main.py
```

### Run with automated scheduling (every 6 hours)
```bash
python scheduler.py
```

### Launch the REST API
```bash
uvicorn api:app --reload
```
Swagger docs at `http://127.0.0.1:8000/docs`

### Launch the dashboard
```bash
streamlit run dashboard.py
```

### Run tests
```bash
pytest tests/test_pipeline.py -v
```

---

## API Endpoints

| Method | Endpoint | Description |
|---|---|---|
| GET | `/` | API info |
| GET | `/jobs` | Latest jobs (paginated) |
| GET | `/jobs/{id}` | Single job by ID |
| GET | `/jobs/search/{keyword}` | Search by title keyword |
| GET | `/analytics/summary` | Avg salary by role |
| GET | `/analytics/by-location` | Offers by market |
| GET | `/analytics/top-companies` | Top hiring companies |
| GET | `/analytics/salary-by-contract` | Salary by contract type |

---

## Lessons Learned

**Parquet over CSV for the Data Lake.** Each pipeline run saves a timestamped Parquet file. Parquet is columnar, compressed, and reads 10x faster than CSV for analytical queries. It's the industry standard for Data Lakes — using it here made the project feel production-grade from the start.

**DuckDB can query Parquet files directly.** One of the most useful discoveries: DuckDB can read Parquet files without loading them into a table first. This means the Data Lake and the Data Warehouse can interact natively, which is exactly how modern lakehouse architectures work.

**TinyMongo breaks on Python 3.13 — always check compatibility before installing.** The original plan was to use TinyMongo as a MongoDB simulator. It caused a RecursionError on Python 3.13 due to an unpatched bug. The decision to switch to TinyDB immediately — rather than downgrading Python — was the right one. Same functionality, no infrastructure.

**API design forces you to think about your data model.** Writing the FastAPI endpoints exposed inconsistencies in the DuckDB views that weren't obvious when querying directly. Having to expose data through a clean API is the best way to find data quality issues.

**Filtering in the dashboard vs filtering at the warehouse level.** The first version of the dashboard filtered everything in Python after loading the full dataset. Moving filters to the DuckDB query layer reduced memory usage and made the dashboard faster.

**schedule is underrated for local pipelines.** Airflow and Prefect are powerful, but they come with significant setup overhead. For a local pipeline running every 6 hours, `schedule` is two lines of code and zero infrastructure. Knowing when to use the simple tool is itself a professional skill.

---

## Roadmap

- [x] Multi-market ETL pipeline (7 European countries)
- [x] Parquet-based local Data Lake
- [x] DuckDB Data Warehouse with analytics views
- [x] NoSQL pipeline history with TinyDB
- [x] REST API with FastAPI (8 endpoints)
- [x] Dark-themed interactive dashboard (Streamlit + Plotly)
- [x] Sidebar filters by role, market and contract type
- [x] Pipeline run history visualization
- [x] Automated tests with pytest (11/11 passing)
- [x] Automated scheduling every 6 hours
- [ ] Cloud deployment
- [ ] Salary prediction model (ML)

---

## Author

**Abderrahim** — Data Engineering portfolio project  
GitHub: [github.com/abderrahimhtml](https://github.com/abderrahimhtml)