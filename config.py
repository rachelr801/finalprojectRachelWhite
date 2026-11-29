# INF601 - Advanced Programming in Python
# Rachel White
# Final Project

import os

class Config:
    SECRET_KEY = os.getenv("SECRET_KEY", "dev-secret-change-me")

    SQLALCHEMY_DATABASE_URI = "sqlite:///pantry.db"

    SQLALCHEMY_TRACK_MODIFICATIONS = False