# INF601 - Advanced Programming in Python
# Rachel White
# Final Project

from flask import Blueprint, request, jsonify
from flask_login import login_required, current_user
from datetime import date, timedelta
from datetime import datetime, timezone
from app.extensions import db
from app.recipe_service import search_pantry_recipes
from app.models import PantryItem
from app.models import Recipe
from app.models import SavedRecipe
from datetime import date
from functools import wraps
from app.models import User

import math

api = Blueprint("api", __name__, url_prefix="/api/v1")

def token_required(func):
    """Require a valid API bearer token."""

    @wraps(func)
    def decorated(*args, **kwargs):
        auth_header = request.headers.get("Authorization", "")

        if not auth_header.startswith("Bearer "):
            return jsonify({
                "status": "error",
                "message": "Missing API token."
            }), 401

        token = auth_header.split(" ", 1)[1]

        user = User.query.filter_by(api_token=token).first()

        if user is None:
            return jsonify({
                "status": "error",
                "message": "Invalid API token."
            }), 401

        return func(user=user, *args, **kwargs)

    return decorated

@api.route("/health", methods=["GET"])
def health():
    """Check whether the API is running."""

    return {
        "status": "success",
        "message": "Pantry to Recipe API is running."
    }, 200


@api.route("/pantry", methods=["GET"])
@token_required
def get_pantry_items(user):
    """Return the authenticated user's pantry items."""

    items = PantryItem.query.filter_by(
        user_id=user.id
    ).order_by(PantryItem.name.asc()).all()

    pantry_items = []

    for item in items:
        pantry_items.append({
            "id": item.id,
            "name": item.name,
            "quantity": item.quantity,
            "unit": item.unit,
            "location": item.location,
            "category": item.category,
            "date_added": (
                item.date_added.isoformat()
                if item.date_added else None
            ),
            "expiration_date": (
                item.expiration_date.isoformat()
                if item.expiration_date else None
            ),
            "notes": item.notes
        })

    return {
        "status": "success",
        "count": len(pantry_items),
        "items": pantry_items
    }, 200

@api.route("/expiring", methods=["GET"])
@token_required
def get_expiring_items(user):
    """Return the user's expired or soon-to-expire items."""

    today = date.today()
    cutoff_date = today + timedelta(days=3)

    items = PantryItem.query.filter(
        PantryItem.user_id == user.id,
        PantryItem.expiration_date.isnot(None),
        PantryItem.expiration_date <= cutoff_date
    ).order_by(PantryItem.expiration_date.asc()).all()

    expiring_items = []

    for item in items:
        expiring_items.append({
            "id": item.id,
            "name": item.name,
            "quantity": item.quantity,
            "unit": item.unit,
            "location": item.location,
            "expiration_date": item.expiration_date.isoformat()
        })

    return {
        "status": "success",
        "count": len(expiring_items),
        "items": expiring_items
    }, 200

@api.route("/recipes/search", methods=["GET"])
@token_required
def search_recipes(user):
    """Search for recipes using the current user's pantry items."""

    recipes = search_pantry_recipes(user.id)

    recipe_results = []

    for recipe in recipes:
        recipe_results.append({
            "meal_id": recipe.meal_id,
            "name": recipe.name,
            "category": recipe.category,
            "cuisine": recipe.cuisine,
            "image_url": recipe.image_url
        })

    return {
        "status": "success",
        "count": len(recipe_results),
        "recipes": recipe_results
    }, 200

@api.route("/recipes/<meal_id>", methods=["GET"])
@token_required
def get_recipe_details(meal_id, user):
    """Return full details for a cached recipe."""

    recipe = Recipe.query.filter_by(
        meal_id=meal_id
    ).first_or_404()

    return {
        "status": "success",
        "recipe": {
            "meal_id": recipe.meal_id,
            "name": recipe.name,
            "category": recipe.category,
            "cuisine": recipe.cuisine,
            "image_url": recipe.image_url,
            "instructions": recipe.instructions,
            "ingredients": recipe.ingredients
        }
    }, 200

@api.route("/saved-recipes", methods=["GET"])
@token_required
def get_saved_recipes(user):
    """Return the current user's saved recipes."""

    saved_recipes = SavedRecipe.query.filter_by(
        user_id=user.id
    ).all()

    results = []

    for saved in saved_recipes:
        recipe = saved.recipe

        results.append({
            "id": saved.id,
            "meal_id": recipe.meal_id,
            "name": recipe.name,
            "date_saved": (
                saved.date_saved.isoformat()
                if saved.date_saved else None
            ),
            "cooked": saved.cooked,
            "date_cooked": (
                saved.date_cooked.isoformat()
                if saved.date_cooked else None
            ),
            "rating": saved.rating,
            "notes": saved.notes
        })

    return {
        "status": "success",
        "count": len(results),
        "recipes": results
    }, 200

@api.route("/saved-recipes/<int:saved_id>/cooked", methods=["POST"])
@token_required
def mark_recipe_cooked(saved_id, user):
    """Mark a saved recipe as cooked."""

    saved = SavedRecipe.query.filter_by(
        id=saved_id,
        user_id=user.id
    ).first_or_404()

    saved.cooked = True
    saved.date_cooked = datetime.now(timezone.utc)

    db.session.commit()

    return {
        "status": "success",
        "message": "Recipe marked as cooked.",
        "recipe": {
            "id": saved.id,
            "name": saved.recipe.name,
            "cooked": saved.cooked,
            "date_cooked": saved.date_cooked.isoformat()
        }
    }, 200

@api.route("/pantry", methods=["POST"])
@token_required
def add_pantry_item(user):
    """Add a pantry item for the user."""

    data = request.get_json(silent=True) or {}

    name = str(data.get("name", "")).strip()
    quantity_text = str(data.get("quantity", "")).strip()
    unit = str(data.get("unit", "")).strip()
    location = str(data.get("location", "")).strip()
    category = str(data.get("category", "")).strip()
    expiration_text = str(data.get("expiration_date", "")).strip()
    notes = str(data.get("notes", "")).strip()

    if not name or not quantity_text or not location:
        return {
            "status": "error",
            "message": "Name, quantity, and location are required."
        }, 400

    if len(name) > 100 or len(unit) > 30:
        return {
            "status": "error",
            "message": "Name or unit is too long."
        }, 400

    try:
        quantity = float(quantity_text)

        if not math.isfinite(quantity) or quantity <= 0:
            raise ValueError

    except ValueError:
        return {
            "status": "error",
            "message": "Quantity must be a number greater than zero."
        }, 400

    if location not in ["pantry", "fridge", "freezer"]:
        return {
            "status": "error",
            "message": "Please select a valid storage location."
        }, 400

    expiration_date = None

    if expiration_text:
        try:
            expiration_date = date.fromisoformat(expiration_text)
        except ValueError:
            return {
                "status": "error",
                "message": "Please enter a valid expiration date."
            }, 400

    new_item = PantryItem(
        name=name,
        quantity=quantity,
        unit=unit,
        location=location,
        category=category,
        expiration_date=expiration_date,
        notes=notes or None,
        date_added=date.today(),
        user_id=user.id
    )

    db.session.add(new_item)
    db.session.commit()

    return {
        "status": "success",
        "message": "Pantry item added successfully.",
        "item": {
            "id": new_item.id,
            "name": new_item.name,
            "quantity": new_item.quantity,
            "unit": new_item.unit,
            "location": new_item.location,
            "category": new_item.category,
            "expiration_date": (
                new_item.expiration_date.isoformat()
                if new_item.expiration_date else None
            )
        }
    }, 201

@api.route("/token", methods=["POST"])
@login_required
def generate_token():
    """Generate or replace the current user's API token.

    Uses the logged-in session (not a bearer token) so a user
    can bootstrap their first API token from the browser.
    """

    token = current_user.generate_api_token()
    db.session.commit()

    return jsonify({
        "status": "success",
        "message": "API token generated successfully.",
        "token": token
    }), 200