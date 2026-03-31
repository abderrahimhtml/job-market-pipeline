import schedule
import time
import logging
from datetime import datetime
from main import run_pipeline

logging.basicConfig(
    filename="logs/pipeline.log",
    level=logging.INFO,
    format="%(asctime)s — %(levelname)s — %(message)s"
)

def job():
    print(f"\n[{datetime.now().strftime('%Y-%m-%d %H:%M:%S')}] Ejecutando pipeline...")
    try:
        run_pipeline()
    except Exception as e:
        logging.error(f"Error en pipeline: {e}")
        print(f"Error: {e}")

# Ejecutar cada 6 horas
schedule.every(6).hours.do(job)

# Ejecutar una vez al arrancar
job()

print("\nScheduler activo — pipeline cada 6 horas. Ctrl+C para parar.")
while True:
    schedule.run_pending()
    time.sleep(60)