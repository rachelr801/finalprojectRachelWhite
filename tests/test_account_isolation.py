# INF601 - Advanced Programming in Python
# Rachel White
# Final Project

from app.extensions import db
from app.models import User, PantryItem


def test_account_isolation(client, app):
    """Verify users cannot edit or delete another user's pantry items."""

    with app.app_context():
        # Create User A.
        user_a = User(
            username="usera",
            email="usera@test.com"
        )
        user_a.set_password("password123")

        # Create User B.
        user_b = User(
            username="userb",
            email="userb@test.com"
        )
        user_b.set_password("password123")

        db.session.add_all([user_a, user_b])
        db.session.commit()

        # Create a pantry item belonging to User B.
        item = PantryItem(
            name="User B's Milk",
            quantity=1,
            unit="carton",
            location="Fridge",
            category="Dairy",
            user_id=user_b.id
        )

        db.session.add(item)
        db.session.commit()

        item_id = item.id

    # Log in as User A.
    response = client.post(
        "/auth/login",
        data={
            "email": "usera@test.com",
            "password": "password123"
        },
        follow_redirects=True
    )

    assert response.status_code == 200

    # User A attempts to edit User B's item.
    response = client.get(f"/pantry/edit/{item_id}")
    assert response.status_code == 404

    # User A attempts to delete User B's item.
    response = client.post(f"/pantry/delete/{item_id}")
    assert response.status_code == 404
