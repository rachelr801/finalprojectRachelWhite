# INF601 - Advanced Programming in Python
# Rachel White
# Final Project

import math

from dateTime import date, timedelta

from flask import (
    Blueprint, 
    render_template, 
    request, 
    redirect, 
    url_for, 
    flash
)
from flask_login import current_user

from app.extensions import db
from app.models import PantryItem, User

pantry = Blueprint("pantry", __name__, url_prefix="/pantry")

def get_current_pantry_user():
    """Get the logged in user or temporary test user"""

    if current_user.is_authenicated:
        return current_user

    return User.query.filter_by(username="testuser").first()

def get_pantry_item(item_id, user_id):
    """Find an item belonging to the specified user."""

    return PantryItem.query.filter_by(
        id=item_id,
        user_id=user_id
    ).first_or_404()

def validate_pantry_form():
    """Validate and return pantry form data."""

    name = request.form.get("name", "").strip()
    quantity_text = request.form.get("quantity", "").strip()
    unit = request.form.get("unit", "").strip()
    location = request.form.get("location", "").strip()
    category = request.form.get("category", "").strip()
    expiration_text = request.get("expiration_date", "").strip()
    notes = request.form.get("notes", "").strip()

    if not name or not quantity_text or not location:
        raise ValueError("Please fill in all required fields.")

    if len(name) > 100 or len(unit) > 30:
        raise ValueError("Name or unit is too long.")

    try:
        quantity = float(quantity_text)

        if not math.isfinite(quantity) or quantity <= 0:
            raise ValueError

    except ValueError:
        raise ValueError("Quantity must be a number greater than zero.")

    if location not in ["pantry", "fridge", "freezer"]:
        raise ValueError("Please select a valid storage location.")

    expiration_date = None

    if expiration_text:
        try:
            expiration_date = date.fromisoformat(expiration_text)
        except ValueError:
            raise ValueError("Please enter a valid expiration date.")

    return {
        "name": name,
        "quantity": quantity,
        "unit": unit,
        "location": location,
        "category": category,
        "expiration_date": expiration_date,
        "notes": notes or None
    }

@pantry.route("/")
def index():
    """Display the current user's pantry items"""

    user = get_current_pantry_user

    if user is None:
        return "No test user found. Run test_database.py first."

    items = (
        PantryItem.query
        .filter_by(user_id=user.id)
        .order_by(
            PantryItem.expiration_date.is_(None),
            PantryItem.expiration_date.asc()
        )
        .all()
    )

    today = date.today()
    soon = today + timedelta(days=3)

    return render_template(
        "pantry.html",
        items=items,
        today=today,
        soon=soon
    )

@pantry.route("/add", methods=["GET", "POST"])
def add_item():
    """Display the add item form and save new pantry items."""

    user = get_current_pantry_user()

    if user is None:
        return "No test user found. Run test_database.py first."

    if request.method == "POST":
        try:
            item_data = validate_pantry_form()

            new_item = PantryItem(
                **item_data,
                date_added=date.today(),
                user_id=user.id
            )

            db.session.add(new_item)
            db.session.commit()

            flash(f"{new_item.name} was added to your pantry!", "success")
            return redirect(url_for("pantry.index"))

        except ValueError as error:
            flash(str(error), "error")
            return redirect(url_for("pantry.add_item"))

    return render_template("add_item.html")

@pantry.route("/edit/<int:item_id>", methods=["GET", "POST"])
def edit_item():
    """Edit an existing pantry item."""

    user = get_current_pantry_user()

    if user is None:
        return "No test user found. Run test_database.py first."

    item = get_pantry_item(item_id, user.id)

    if request.method == "POST":
        try:
            item_data = validate_pantry_item()

            for field, value in item_data.items():
                setattr(item, field, value)

            db.session.commit()

            flash(f"{item.name} ws updated!", "success")
            return redirect(url_for("pantry.index"))

        except ValueError as error:
            db.session.rollback()
            flash(str(error), "error")
            return redirect(url_for("pantry.edit_item", item_id=item.id))

        return render_template("add_item.html", item=item, editing=True)

def delete_item(item_id):
    """Delete an existing pantry item."""

    user = get_current_pantry_user()

    if user is None:
        return "No test user found. Run test_database.py first."

    item = get_pantry_item(item_id, user.id)

    db.session.delete(item)
    db.session.commit()

    flash(f"{item.name} was deleted from your pantry.", "success")

    return redirect(url_for("pantry.index"))