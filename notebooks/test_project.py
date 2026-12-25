
from pathlib import Path
import pandas as pd

BASE_DIR = Path(__file__).resolve().parent.parent


def test_app_file_exists():
    assert (BASE_DIR / "app.py").exists()


def test_readme_exists():
    assert (BASE_DIR / "README.md").exists()


def test_fitness_csv_exists():
    assert (BASE_DIR / "data/fitness_apps.csv").exists()


def test_verified_research_csv_exists():
    assert (BASE_DIR / "data/verified_research.csv").exists()


def test_fitness_csv_has_data():
    df = pd.read_csv(BASE_DIR / "data/fitness_apps.csv")
    assert not df.empty


def test_fitness_csv_columns():
    df = pd.read_csv(BASE_DIR / "data/fitness_apps.csv")

    required_columns = [
        "App_Name",
        "Website",
        "Category",
        "Subscription",
        "Workout_Types"
    ]

    for column in required_columns:
        assert column in df.columns


def test_two_fitness_apps_exist():
    df = pd.read_csv(BASE_DIR / "data/fitness_apps.csv")

    app_names = df["App_Name"].tolist()

    assert "Nike Training Club" in app_names
    assert "Freeletics" in app_names


def test_verified_research_has_data():
    df = pd.read_csv(BASE_DIR / "data/verified_research.csv")
    assert not df.empty
