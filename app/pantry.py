# INF601 - Advanced Programming in Python
# Rachel White
# Final Project

import math

from dateTime import date, timedelta

from flask import Blueprint, render_template, request, redirect, url_for, flash
from flask_login import current_user

from app.models import PantryItem

from app.extensions import db
from app.models import PantryItem, User

pantry = Blueprint("pantry", __name__, url_prefix="/pantry")

def get_current_pantry_user():
    """Get the logged in user or temporary test user"""

    if current_user.is_authenicated:
        return current_user

    return User.query.filter_by(username="testuser").first()

@pantry.route("/")
@login_required
def index():
    """Display the current user's pantry items"""

    user = get_current_pantry_user

    if user is None:
        return "No test user found. Run test_database.py first."

    items = (
        PantryItem.query
        .filter_by(user_id=current_user.id)
        .order_by(PantryItem.expiration_date.asc())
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

        name = request.form.get("name", "").strip()
        quantity_text = request.form.get("quantity", "").strip()
        unit = request.form.get("unit", "").strip()
        location = request.form.get("location", "").strip()
        category = request.form.get("category", "").strip()
        expiration_text = request.get("expiration_date", "").strip()
        notes = request.form.get("notes", "").strip()

        #check required fields
        if not name or not quantity_text or not location:
            flash("Please fill in all required fields.", "error")
            return redirect(url_for("pantry.add_item"))

        #validate quantity
        try:
            quantity = float(quantity_text)

            if not math.isfinite(quantity) or quantity <= 0:
                raise ValueError

        except ValueError:
            flash("Quantity must be a number greater than zero.", "error")
            return redirect(url_for("pantry.add_item"))

        #validate location
        if location not in ["pantry", "fridge", "freezer"]:
            flash("Please select a valid storage location.", "error")
            return redirect(url_for("pantry.add_item"))

        #convert expiration date text into a Python date
        expiration_date = None

        if expiration_text:
            try:
                expiration_date = date.fromisoformat(expiration_text)
            except ValueError:
                flash("Please enter a valid expiration date.", "error")
                return redirect(url_for("pantry.add_item"))

        #create the new pantry item
        new_item = PantryItem(
            name=name,
            quantity=quantity,
            unit=unit or "item",
            location=location,
            category=category or None,
            date_added=date.today(),
            expiration_date=expiration_date,
            notes=notes or None,
            user_id=user.id
        )

        #save to SQLite
        db.session.add(new_item)
        db.session.commit()

        flash(f"{name} was added to your pantry!", "sucess")

        return redirect(url_for("pantry.index"))

    return render_template("add_item.html")