# INF601 - Advanced Programming in Python
# Rachel White
# Final Project

import os
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent

class Config:
    SECRET_KEY = os.getenv("SECRET_KEY", "dev-only-key")

    SQLALCHEMY_DATABASE_URI = (
        os.getenv("DATABASE_URL")
        or f"sqlite:///{BASE_DIR / 'instance' / 'pantry.db'}"
    )

    SQLALCHEMY_TRACK_MODIFICATIONS = False

    #TheMealDB API Settings
    THEMEALDB_API_KEY = os.getenv("THEMEALDB_API_KEY", "1")
    THEMEALDB_BASE_URL = "https://www.themealdb.com/api/json/v1"