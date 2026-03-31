import requests
import os
from dotenv import load_dotenv
import logging

load_dotenv()

APP_ID  = os.getenv("ADZUNA_APP_ID")
APP_KEY = os.getenv("ADZUNA_APP_KEY")

SEARCHES = [
    # UK
    {"what": "data engineer",   "where": "london",     "country": "gb"},
    {"what": "python developer", "where": "london",    "country": "gb"},
    # Alemania
    {"what": "data engineer",   "where": "berlin",     "country": "de"},
    {"what": "data analyst",    "where": "munich",     "country": "de"},
    # Países Bajos
    {"what": "data engineer",   "where": "amsterdam",  "country": "nl"},
    {"what": "python developer", "where": "amsterdam", "country": "nl"},
    # Francia
    {"what": "data engineer",   "where": "paris",      "country": "fr"},
    {"what": "data analyst",    "where": "paris",      "country": "fr"},
    # España
    {"what": "data engineer",   "where": "madrid",     "country": "es"},
    {"what": "data analyst",    "where": "barcelona",  "country": "es"},
    # Noruega
    {"what": "data engineer",   "where": "oslo",       "country": "no"},
    # Suecia
    {"what": "data engineer",   "where": "stockholm",  "country": "se"},
    {"what": "data analyst",    "where": "stockholm",  "country": "se"},
]

def extract() -> list:
    all_jobs = []
    for search in SEARCHES:
        url = (
                f"https://api.adzuna.com/v1/api/jobs/{search['country']}/search/1"
                f"?app_id={APP_ID}&app_key={APP_KEY}"
                f"&results_per_page=50"
                f"&what={search['what'].replace(' ', '+')}"
                f"&where={search['where']}"
                f"&content-type=application/json"
            )
        try:
            response = requests.get(url, timeout=10)
            response.raise_for_status()
            jobs = response.json().get("results", [])
            for job in jobs:
                job["search_query"] = search["what"]
                job["search_location"] = search["where"]
            all_jobs.extend(jobs)
            logging.info(f"Extraidos {len(jobs)} jobs: {search['what']} en {search['where']}")
        except Exception as e:
            logging.error(f"Error extrayendo {search}: {e}")
    return all_jobs

if __name__ == "__main__":
    jobs = extract()
    print(f"Total jobs extraidos: {len(jobs)}")
    print(jobs[0] if jobs else "Sin resultados")