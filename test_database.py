
from datetime import date, timedelta

from app import create_app
from app.extensions import db
from app.models import User, PantryItem

app = create_app()

with app.app_context():

    # Create or retrieve the test user
    user = User.query.filter_by(username="testuser").first()

    if user is None:
        user = User(
            username="testuser",
            email="test@example.com"
        )
        user.set_password("TestPassword123!")
        db.session.add(user)
        db.session.commit()
        print("Test user created.")
    else:
        print("Test user already exists.")

    # Add sample pantry items if the user has none
    if not user.pantry_items:
        sample_items = [
            PantryItem(
                name="Milk",
                quantity=1,
                unit="gallon",
                location="fridge",
                expiration_date=date.today() + timedelta(days=2),
                user_id=user.id
            ),
            PantryItem(
                name="Eggs",
                quantity=12,
                unit="eggs",
                location="fridge",
                expiration_date=date.today() + timedelta(days=10),
                user_id=user.id
            ),
            PantryItem(
                name="Spinach",
                quantity=1,
                unit="bag",
                location="fridge",
                expiration_date=date.today() + timedelta(days=1),
                user_id=user.id
            )
        ]

        db.session.add_all(sample_items)
        db.session.commit()
        print("Sample pantry items created.")
    else:
        print("Test pantry items already exist.")

    print("\nCurrent pantry:")
    for item in user.pantry_items:
        print(f"- {item.name}: {item.quantity} {item.unit}")
