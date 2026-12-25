
import logging
from pathlib import Path

# Project directory
BASE_DIR = Path(__file__).resolve().parent.parent

# Logs directory
LOG_DIR = BASE_DIR / "logs"
LOG_DIR.mkdir(exist_ok=True)

# Log file
LOG_FILE = LOG_DIR / "project.log"

# Configure logging
logging.basicConfig(
    filename=LOG_FILE,
    level=logging.INFO,
    format="%(asctime)s - %(levelname)s - %(message)s",
    force=True
)

# Create logger
logger = logging.getLogger(__name__)


def analyze_fitness_apps():
    logger.info("Fitness application analysis started")

    try:
        logger.info("Loading fitness application data")

        import pandas as pd

        file_path = BASE_DIR / "data" / "fitness_apps.csv"
        df = pd.read_csv(file_path)

        logger.info("Data loaded successfully")
        logger.info("Total applications: %s", len(df))

        print(df)

        logger.info("Fitness application analysis completed")

    except FileNotFoundError:
        logger.error("Fitness CSV file not found")

    except Exception:
        logger.exception("Unexpected error occurred")


if __name__ == "__main__":
    analyze_fitness_apps()
