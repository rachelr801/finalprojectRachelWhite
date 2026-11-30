# INF601 - Advanced Programming in Python
# Rachel White
# Final Project

from dateTime import date, timedelta

from flask import Blueprrint, render_template
from flask_login import login_required, current_user

from app.models import PantryItem

pantry = Blueprint("pantry", __name__, url_prefix="/pantry")

@pantry.route("/")
@login_required
def index():
    """Display the current user's pantry items"""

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