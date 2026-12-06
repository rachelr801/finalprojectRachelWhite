
# INF601 - Advanced Programming in Python
# Rachel White
# Final Project - Account Isolation Test

from app import create_app
from app.extensions import db
from app.models import User, PantryItem


app = create_app()


def test_account_isolation():
    with app.app_context():
        # Create two separate users
        user_a = User.query.filter_by(email="usera@test.com").first()
        if not user_a:
            user_a = User(username="usera", email="usera@test.com")
            user_a.set_password("password123")
            db.session.add(user_a)

        user_b = User.query.filter_by(email="userb@test.com").first()
        if not user_b:
            user_b = User(username="userb", email="userb@test.com")
            user_b.set_password("password123")
            db.session.add(user_b)

        db.session.commit()

        # Give User B a pantry item
        item = PantryItem.query.filter_by(
            name="User B's Milk",
            user_id=user_b.id
        ).first()

        if not item:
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

    # Create a test browser for User A
    client = app.test_client()

    # Log in as User A
    response = client.post(
        "/auth/login",
        data={
            "email": "usera@test.com",
            "password": "password123"
        },
        follow_redirects=True
    )

    assert response.status_code == 200
    print("User A logged in successfully.")

    # User A tries to access User B's edit page
    response = client.get(f"/pantry/edit/{item_id}")

    assert response.status_code == 404
    print("PASS: User A cannot edit User B's pantry item.")

    # User A tries to delete User B's item
    response = client.post(f"/pantry/delete/{item_id}")

    assert response.status_code == 404
    print("PASS: User A cannot delete User B's pantry item.")

    print("\nAll account isolation tests passed!")


if __name__ == "__main__":
    test_account_isolation()