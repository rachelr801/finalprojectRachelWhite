# INF601 - Advanced Programming in Python
# Rachel White
# Final Project

from flask_sqlalchemy import SQLAlchemy
from flask_login import LoginManager
from flask_migrate import Migrate

#database extension
db = SQLAlchemy()

#login management extension
login_manager = LoginManager()

#redirect users to the login page if they access protected pages
login_manager.login_view = "auth.login"

#message displayed when a user needs to log in
login_manager.login_message = "Please log in to access this page."

#database migration extension
migrate = Migrate()


