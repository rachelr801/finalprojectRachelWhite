# INF601 - Advanced Programming in Python
# Rachel White
# Final Project

import os

from flask import Flask
from flask_sqlalchemy import SQLAlchemy
from dotenv import load_dotenv

from config import Config

load_dotenv()

db = SQLAlchemy()

def create_app():
    app = flask(__name__)

    app.config.from_object(Config)

    #make sure instace directory existws
    os.makedirs(app.instance_path, exist_ok=True)

    #initialize SQLAlchemy
    db.init_app(app)

    #import models so SQLAlchemy knows about them
    from app import models

    #register routes
    from app.routes import main
    app.register_blueprint(main)

    #create database tables
    with app.app_context():
        db.create_all()

    return app

