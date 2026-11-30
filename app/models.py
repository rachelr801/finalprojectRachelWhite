# INF601 - Advanced Programming in Python
# Rachel White
# Final Project

from datetime import date, datetime, timezone

from flask_login import UserMixin
from werkzeug.security import generate_password_hash, check_password_hash

from app.extensions import db

class User(UserMixin, db.Model):
    id = db.Column(db.Integer, primary_key=True)

    username = db.Column(
        db.String(80),
        unique=True,
        nullable=False
    )
    
    email = db.Column(
        db.String(120),
        unique=True,
        nullable=False
    )

    password_hash = db.Column(
        db.String(256),
        nullable=False
    )

    pantry_items = db.relationship(
        "PantryItem",
        backref="user",
        cascade="all, delete-orphan"
    )

    saved_recipes = db.relationship(
        "SavedRecipe",
        backref="user",
        cascade="all, delete-orphan"
    )

    def set_password(self, password):
        self.password_hash = generate_password_hash(password)

    def check_password(self, password):
        return check_password_hash(
            self.password_hash,
            password
        )

    def __repr__(self):
        return f"<User {self.username}>"

class PantryItem(db.Model):
    """A food item stored in a user's pantry or fridge"""
    id = db.Column(db.Integer, primary_key=True)

    ingredient = db.Column(
        db.String(100),
        nullable=False
    )

    quantity = db.Column(
        db.Float,
        nullable=True
    )

    unit = db.Column(
        db.String(30),
        nullable=True
    )

    location = db.Column(
        db.String(30),
        nullable=False,
        default="Pantry"
    )

    expiration_date = db.Column(
        db.Date,
        nullable=True
    )

    date_added = db.Column(
        db.Date,
        default=date.today
    )

    user_id = db.Column(
        db.Integer,
        db.ForeignKey("user.id"),
        nullable=False
    )

    def days_until_expiration(self):
        if self.expiration_date is None:
            return None

        return (self.expiration_date - date.today()).days

    def is_expiring_soon(self):
        days = self.days_until_expiration()

        return days is not None and 0 <= days <= 3

class Recipe(db.Model):
    id = db.Column(db.Integer, primary_key=True)

    #The ID assigned by TheMealDB
    mealdb_id = db.Column(
        db.String(20),
        unique=True,
        nullable=False
    )

    name = db.Column(
        db.String(200),
        nullable=False
    )

    category = db.Column(
        db.String(100),
        nullable=True
    )

    instructions = db.Column(
        db.Text,
        nullable=True
    )

    image_url = db.Column(
        db.String(500),
        nullable=True
    )

    #Cache the API's ingredient and measurement information
    ingredients_json = db.Column(
        db.Text,
        nullable=True
    )

    last_update = db.Column(
        db.DateTime,
        default=datetime.utcnow
    )

class SavedRecipe(db.Model):
    id = db.Column(db.Integer, primary_key=True)

    user_id = db.Column(
        db.Integer,
        db.ForeignKey("user.id"),
        nullable=False
    )

    recipe_id = db.Column(
        db.Integer, 
        db.ForeignKey("recipe.id"),
        nullable=False
    )

    cooked = db.Column(
        db.Boolean,
        default=False
    )

    rating = db.Column(
        db.Integer,
        nullable=True
    )

    notes = db.Column(
        db.Text,
        nullable=True
    )

    date_cooked = db.Column(
        db.Date,
        nullable=True
    )

    recipe = db.relationship(
        "Recipe",
        backref="saved_by_users"
    )

class ApiToken(db.Model):
    id = db.Column(db.Integer, primary_key=True)

    user_id = db.Column(
        db.Integer,
        db.ForeignKey("user.id"),
        nullable=False
    )

    token_hash = db.Column(
        db.String(256),
        unique=True,
        nullable=False
    )

    created_at = db.Column(
        db.DateTime,
        default=lambda: datetime.now(timezone.utc),
        nullable=False
    )

    revoked = db.Column(
        db.Boolean,
        default=False,
        nullable=False
    )