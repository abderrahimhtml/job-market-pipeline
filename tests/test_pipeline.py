import pytest
import pandas as pd
import sys, os
sys.path.append(os.path.join(os.path.dirname(__file__), '..', 'src'))

from transform import transform

SAMPLE_JOBS = [
    {
        "id": "1", "title": "Data Engineer",
        "company": {"display_name": "TechCorp"},
        "location": {"display_name": "London, UK", "area": ["UK", "London"]},
        "salary_min": 50000, "salary_max": 70000,
        "contract_type": "permanent",
        "category": {"label": "IT Jobs"},
        "description": "Great job",
        "search_query": "data engineer",
        "search_location": "london",
        "created": "2024-01-01T00:00:00Z"
    },
    {
        "id": "2", "title": "Data Analyst",
        "company": {"display_name": "DataCo"},
        "location": {"display_name": "Berlin, DE", "area": ["DE", "Berlin"]},
        "salary_min": 40000, "salary_max": 55000,
        "contract_type": "contract",
        "category": {"label": "IT Jobs"},
        "description": "Nice role",
        "search_query": "data analyst",
        "search_location": "berlin",
        "created": "2024-01-01T00:00:00Z"
    },
    {
        "id": "3", "title": "Python Developer",
        "company": {"display_name": "PyLtd"},
        "location": {"display_name": "Amsterdam, NL", "area": ["NL", "Amsterdam"]},
        "salary_min": None, "salary_max": None,
        "contract_type": "permanent",
        "category": {"label": "IT Jobs"},
        "description": "Python role",
        "search_query": "python developer",
        "search_location": "amsterdam",
        "created": "2024-01-01T00:00:00Z"
    },
]

def test_transform_returns_dataframe():
    df = transform(SAMPLE_JOBS)
    assert isinstance(df, pd.DataFrame)

def test_transform_has_correct_columns():
    df = transform(SAMPLE_JOBS)
    for col in ["id", "title", "company", "salary_avg", "location"]:
        assert col in df.columns

def test_transform_drops_null_titles():
    df = transform(SAMPLE_JOBS)
    assert df["title"].isna().sum() == 0

def test_transform_calculates_salary_avg():
    df = transform(SAMPLE_JOBS)
    row = df[df["id"] == "1"].iloc[0]
    assert row["salary_avg"] == 60000.0

def test_transform_deduplicates():
    duplicated = SAMPLE_JOBS + [SAMPLE_JOBS[0]]
    df = transform(duplicated)
    assert df["id"].duplicated().sum() == 0

def test_transform_saves_parquet():
    import glob
    transform(SAMPLE_JOBS)
    files = glob.glob("data/raw/*.parquet")
    assert len(files) > 0

def test_transform_empty_input():
    df = transform([])
    assert df.empty

def test_salary_columns_are_numeric():
    df = transform(SAMPLE_JOBS)
    assert pd.api.types.is_numeric_dtype(df["salary_avg"])

def test_extracted_at_column_exists():
    df = transform(SAMPLE_JOBS)
    assert "extracted_at" in df.columns

def test_search_query_column_exists():
    df = transform(SAMPLE_JOBS)
    assert "search_query" in df.columns

def test_transform_handles_missing_salary():
    df = transform(SAMPLE_JOBS)
    row = df[df["id"] == "3"].iloc[0]
    assert pd.isna(row["salary_avg"])