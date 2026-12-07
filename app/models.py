# INF601 - Advanced Programming in Python
# Rachel White
# Final Project

import json

from datetime import date, datetime, timezone

from flask_login import UserMixin
from werkzeug.security import generate_password_hash, check_password_hash

from app.extensions import db

class User(UserMixin, db.Model):
    """A registered user of Pantry to Recipe."""

    id = db.Column(db.Integer, primary_key=True)

    username = db.Column(db.String(80), unique=True, nullable=False)
    email = db.Column(db.String(120), unique=True, nullable=False)

    password_hash = db.Column(db.String(256), nullable=False)
    api_token = db.Column(db.String(64), unique=True, nullable=True)

    # One user can own many pantry items
    pantry_items = db.relationship(
        "PantryItem",
        backref="owner",
        lazy=True,
        cascade="all, delete-orphan"
    )

    # One user can save many recipes
    saved_recipes = db.relationship(
        "SavedRecipe",
        backref="user",
        lazy=True,
        cascade="all, delete-orphan"
    )

    def set_password(self, password):
        """Hash and store a password."""
        self.password_hash = generate_password_hash(password)

    def check_password(self, password):
        """Verify a password against its stored hash."""
        return check_password_hash(self.password_hash, password)

    def generate_api_token(self):
        """Generate a secure API token for this user."""

        import secrets

        self.api_token = secrets.token_hex(32)
        return self.api_token

    def __repr__(self):
        return f"<User {self.username}>"


class PantryItem(db.Model):
    """A food item stored in a user's pantry or fridge."""

    id = db.Column(db.Integer, primary_key=True)

    name = db.Column(db.String(100), nullable=False)
    quantity = db.Column(db.Float, default=1.0, nullable=False)
    unit = db.Column(db.String(30), default="item")

    location = db.Column(db.String(20), default="pantry", nullable=False)

    category = db.Column(db.String(50))

    date_added = db.Column(db.Date, default=date.today, nullable=False)
    expiration_date = db.Column(db.Date)

    notes = db.Column(db.Text)

    # Connect each food item to the user who owns it
    user_id = db.Column(
        db.Integer,
        db.ForeignKey("user.id"),
        nullable=False
    )

    def __repr__(self):
        return f"<PantryItem {self.name}>"

class Recipe(db.Model):
    """A recipe retrieved from TheMealDB and cached locally."""

    id = db.Column(db.Integer, primary_key=True)

    # TheMealDB's unique recipe ID
    meal_id = db.Column(db.String(20), unique=True, nullable=False)

    name = db.Column(db.String(150), nullable=False)

    category = db.Column(db.String(100))
    cuisine = db.Column(db.String(100))

    image_url = db.Column(db.String(500))

    instructions = db.Column(db.Text)

    # Store recipe ingredients and measurements as JSON
    ingredients_json = db.Column(db.Text)

    date_cached = db.Column(
        db.DateTime,
        default=lambda: datetime.now(timezone.utc),
        nullable=False
    )

    @property
    def ingredients(self):
        """Convert stored JSON ingredient data into a Python list."""

        if not self.ingredients_json:
            return []

        try:
            return json.loads(self.ingredients_json)
        except (json.JSONDecodeError, TypeError):
            return []

    def __repr__(self):
        return f"<Recipe {self.name}>"


class SavedRecipe(db.Model):
    """A recipe saved by a user."""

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

    date_saved = db.Column(
        db.DateTime,
        default=lambda: datetime.now(timezone.utc),
        nullable=False
    )

    cooked = db.Column(
        db.Boolean,
        default=False,
        nullable=False
    )

    date_cooked = db.Column(db.DateTime)

    rating = db.Column(db.Integer)

    notes = db.Column(db.Text)

    # Connect the saved recipe to the cached recipe
    recipe = db.relationship(
        "Recipe",
        backref=db.backref("saved_by_users", lazy=True)
    )

    # Prevent the same user from saving a recipe twice
    __table_args__ = (
        db.UniqueConstraint(
            "user_id",
            "recipe_id",
            name="unique_saved_recipe"
        ),
    )

    def __repr__(self):
        return f"<SavedRecipe user={self.user_id} recipe={self.recipe_id}>"