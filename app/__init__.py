# INF601 - Advanced Programming in Python
# Rachel White
# Final Project

import os

from flask import Flask
from config import Config
from app.extensions import db, login_manager, migrate
from app.routes import main
from app.models import User
from app.pantry import pantry
from app.auth import auth
from app.api.routes import api

def create_app(config_class=Config):
    app = Flask(__name__)

    app.config.from_object(config_class)

    #make sure instace directory existws
    os.makedirs(app.instance_path, exist_ok=True)

    #initialize extensions
    db.init_app(app)
    login_manager.init_app(app)
    migrate.init_app(app, db)

    #register blueprints
    app.register_blueprint(main)
    app.register_blueprint(pantry)
    app.register_blueprint(auth)
    app.register_blueprint(api)

    # Load a user by their ID
    @login_manager.user_loader
    def load_user(user_id):
        return db.session.get(User, int(user_id))

    #create database tables
    with app.app_context():
        db.create_all()

    return app

