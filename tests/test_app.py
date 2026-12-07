# INF601 - Advanced Programming in Python
# Rachel White
# Final Project

def test_home_page(client):
    """Test that the home page loads successfully."""
    response = client.get("/")

    assert response.status_code == 200
    assert b"Pantry to Recipe" in response.data


def test_user_registration(client):
    """Test that a new user can register."""
    response = client.post(
        "/auth/register",
        data={
            "username": "testuser",
            "email": "test@example.com",
            "password": "TestPassword123!",
            "confirm_password": "TestPassword123!"
        },
        follow_redirects=True
    )

    assert response.status_code == 200
    assert b"testuser" in response.data or b"success" in response.data.lower()


def test_user_login(client):
    """Test that an existing user can log in."""

    # Create a user first.
    client.post(
        "/auth/register",
        data={
            "username": "loginuser",
            "email": "login@example.com",
            "password": "TestPassword123!",
            "confirm_password": "TestPassword123!"
        },
        follow_redirects=True
    )

    # Attempt to log in.
    response = client.post(
        "/auth/login",
        data={
            "email": "login@example.com",
            "password": "TestPassword123!"
        },
        follow_redirects=True
    )

    assert response.status_code == 200
    with client.session_transaction() as session:
        assert "_user_id" in session

    

def test_login_with_wrong_password(client):
    """Test that an incorrect password is rejected."""

    # Register a new user.
    client.post(
        "/auth/register",
        data={
            "username": "wrongpassuser",
            "email": "wrongpass@example.com",
            "password": "CorrectPassword123!",
            "confirm_password": "CorrectPassword123!"
        },
        follow_redirects=True
    )

    # Log out to ensure the user is not already authenticated.
    client.get("/auth/logout", follow_redirects=True)

    # Attempt login with an incorrect password.
    response = client.post(
        "/auth/login",
        data={
            "email": "wrongpass@example.com",
            "password": "WrongPassword123!"
        },
        follow_redirects=True
    )

    assert response.status_code == 200

    with client.session_transaction() as session:
        assert "_user_id" not in session


def test_pantry_requires_login(client):
    """Test that unauthenticated users cannot access the pantry."""

    response = client.get("/pantry/")

    # Flask should redirect the user to the login page.
    assert response.status_code == 302
    assert "/auth/login" in response.headers["Location"]



def test_add_pantry_item(client, app):
    """Test that a logged-in user can add a pantry item."""

    # Register a user.
    client.post(
        "/auth/register",
        data={
            "username": "pantryuser",
            "email": "pantry@example.com",
            "password": "TestPassword123!",
            "confirm_password": "TestPassword123!"
        }
    )

    # Log out after registration.
    client.get("/auth/logout")

    # Log in.
    client.post(
        "/auth/login",
        data={
            "email": "pantry@example.com",
            "password": "TestPassword123!"
        }
    )

    # Submit the pantry item form.
    response = client.post(
        "/pantry/add",
        data={
            "name": "Milk",
            "quantity": "1",
            "unit": "gallon",
            "location": "fridge",
            "category": "Dairy",
            "expiration_date": "2026-12-20",
            "notes": "Test pantry item"
        },
        follow_redirects=True
    )

    assert response.status_code == 200
    assert b"Milk" in response.data

    # Verify that the item was saved to the database.
    with app.app_context():
        from app.models import PantryItem

        item = PantryItem.query.filter_by(name="Milk").first()

        assert item is not None
        assert item.quantity == 1
        assert item.location == "fridge"
        assert item.category == "Dairy"


def test_edit_pantry_item(client, app):
    """Test that a user can edit their own pantry item."""

    from app.models import User, PantryItem
    from app.extensions import db

    # Create a user and pantry item.
    with app.app_context():
        user = User(
            username="edituser",
            email="edit@example.com"
        )
        user.set_password("TestPassword123!")
        db.session.add(user)
        db.session.commit()

        item = PantryItem(
            name="Old Milk",
            quantity=1,
            unit="gallon",
            location="fridge",
            category="Dairy",
            user_id=user.id
        )
        db.session.add(item)
        db.session.commit()

        item_id = item.id

    # Log in.
    client.post(
        "/auth/login",
        data={
            "email": "edit@example.com",
            "password": "TestPassword123!"
        }
    )

    # Submit updated information.
    response = client.post(
        f"/pantry/edit/{item_id}",
        data={
            "name": "New Milk",
            "quantity": "2",
            "unit": "gallons",
            "location": "fridge",
            "category": "Dairy",
            "expiration_date": "2026-12-20",
            "notes": "Updated test item"
        },
        follow_redirects=True
    )

    assert response.status_code == 200

    # Verify the database was updated.
    with app.app_context():
        updated_item = db.session.get(PantryItem, item_id)

        assert updated_item.name == "New Milk"
        assert updated_item.quantity == 2
        assert updated_item.unit == "gallons"


def test_delete_pantry_item(client, app):
    """Test that a user can delete their own pantry item."""

    from app.models import User, PantryItem
    from app.extensions import db

    # Create a user and pantry item.
    with app.app_context():
        user = User(
            username="deleteuser",
            email="delete@example.com"
        )
        user.set_password("TestPassword123!")
        db.session.add(user)
        db.session.commit()

        item = PantryItem(
            name="Delete Me",
            quantity=1,
            unit="can",
            location="pantry",
            category="Canned Goods",
            user_id=user.id
        )
        db.session.add(item)
        db.session.commit()

        item_id = item.id

    # Log in.
    client.post(
        "/auth/login",
        data={
            "email": "delete@example.com",
            "password": "TestPassword123!"
        }
    )

    # Delete the pantry item.
    response = client.post(
        f"/pantry/delete/{item_id}",
        follow_redirects=True
    )

    assert response.status_code == 200

    # Verify that the item no longer exists.
    with app.app_context():
        deleted_item = db.session.get(PantryItem, item_id)
        assert deleted_item is None

def test_expired_filter(client, app):
    """Test that the expired filter only displays expired items."""

    from datetime import date, timedelta
    from app.models import User, PantryItem
    from app.extensions import db

    # Create a user and pantry items.
    with app.app_context():
        user = User(
            username="filteruser",
            email="filter@example.com"
        )
        user.set_password("TestPassword123!")
        db.session.add(user)
        db.session.commit()

        expired_item = PantryItem(
            name="Expired Milk",
            quantity=1,
            unit="gallon",
            location="fridge",
            category="Dairy",
            expiration_date=date.today() - timedelta(days=2),
            user_id=user.id
        )

        fresh_item = PantryItem(
            name="Fresh Eggs",
            quantity=1,
            unit="dozen",
            location="fridge",
            category="Dairy",
            expiration_date=date.today() + timedelta(days=10),
            user_id=user.id
        )

        db.session.add_all([expired_item, fresh_item])
        db.session.commit()

    # Log in.
    client.post(
        "/auth/login",
        data={
            "email": "filter@example.com",
            "password": "TestPassword123!"
        }
    )

    # View only expired items.
    response = client.get("/pantry/?filter=expired")

    assert response.status_code == 200
    assert b"Expired Milk" in response.data
    assert b"Fresh Eggs" not in response.data

def test_expiring_filter(client, app):
    """Test that the expiring filter displays items expiring within three days."""

    from datetime import date, timedelta
    from app.models import User, PantryItem
    from app.extensions import db

    with app.app_context():
        user = User(
            username="expiringuser",
            email="expiring@example.com"
        )
        user.set_password("TestPassword123!")
        db.session.add(user)
        db.session.commit()

        expiring_item = PantryItem(
            name="Expiring Yogurt",
            quantity=1,
            unit="container",
            location="fridge",
            category="Dairy",
            expiration_date=date.today() + timedelta(days=2),
            user_id=user.id
        )

        fresh_item = PantryItem(
            name="Fresh Cheese",
            quantity=1,
            unit="package",
            location="fridge",
            category="Dairy",
            expiration_date=date.today() + timedelta(days=10),
            user_id=user.id
        )

        db.session.add_all([expiring_item, fresh_item])
        db.session.commit()

    client.post(
        "/auth/login",
        data={
            "email": "expiring@example.com",
            "password": "TestPassword123!"
        }
    )

    response = client.get("/pantry/?filter=expiring")

    assert response.status_code == 200
    assert b"Expiring Yogurt" in response.data
    assert b"Fresh Cheese" not in response.data

def test_fresh_filter(client, app):
    """Test that the fresh filter displays items expiring after three days."""

    from datetime import date, timedelta
    from app.models import User, PantryItem
    from app.extensions import db

    with app.app_context():
        user = User(
            username="freshuser",
            email="fresh@example.com"
        )
        user.set_password("TestPassword123!")
        db.session.add(user)
        db.session.commit()

        fresh_item = PantryItem(
            name="Fresh Apples",
            quantity=5,
            unit="pieces",
            location="fridge",
            category="Fruits",
            expiration_date=date.today() + timedelta(days=10),
            user_id=user.id
        )

        expiring_item = PantryItem(
            name="Expiring Bananas",
            quantity=3,
            unit="pieces",
            location="pantry",
            category="Fruits",
            expiration_date=date.today() + timedelta(days=2),
            user_id=user.id
        )

        db.session.add_all([fresh_item, expiring_item])
        db.session.commit()

    client.post(
        "/auth/login",
        data={
            "email": "fresh@example.com",
            "password": "TestPassword123!"
        }
    )

    response = client.get("/pantry/?filter=fresh")

    assert response.status_code == 200
    assert b"Fresh Apples" in response.data
    assert b"Expiring Bananas" not in response.data

def test_pantry_search(client, app):
    """Test that pantry search returns matching items."""

    from app.models import User, PantryItem
    from app.extensions import db

    with app.app_context():
        user = User(
            username="searchuser",
            email="search@example.com"
        )
        user.set_password("TestPassword123!")
        db.session.add(user)
        db.session.commit()

        milk = PantryItem(
            name="Whole Milk",
            quantity=1,
            unit="gallon",
            location="fridge",
            category="Dairy",
            user_id=user.id
        )

        apples = PantryItem(
            name="Apples",
            quantity=5,
            unit="pieces",
            location="fridge",
            category="Fruits",
            user_id=user.id
        )

        db.session.add_all([milk, apples])
        db.session.commit()

    client.post(
        "/auth/login",
        data={
            "email": "search@example.com",
            "password": "TestPassword123!"
        }
    )

    response = client.get("/pantry/?search=Milk")

    assert response.status_code == 200
    assert b"Whole Milk" in response.data
    assert b"Apples" not in response.data

def test_pantry_search_case_insensitive(client, app):
    """Test that pantry search ignores capitalization."""

    from app.models import User, PantryItem
    from app.extensions import db

    with app.app_context():
        user = User(
            username="caseuser",
            email="case@example.com"
        )
        user.set_password("TestPassword123!")
        db.session.add(user)
        db.session.commit()

        item = PantryItem(
            name="Whole Milk",
            quantity=1,
            unit="gallon",
            location="fridge",
            category="Dairy",
            user_id=user.id
        )

        db.session.add(item)
        db.session.commit()

    client.post(
        "/auth/login",
        data={
            "email": "case@example.com",
            "password": "TestPassword123!"
        }
    )

    response = client.get("/pantry/?search=milk")

    assert response.status_code == 200
    assert b"Whole Milk" in response.data

def test_save_recipe(client, app):
    """Test that a user can save a recipe."""

    from app.models import User, Recipe, SavedRecipe
    from app.extensions import db

    with app.app_context():
        user = User(
            username="saveuser",
            email="save@example.com"
        )
        user.set_password("TestPassword123!")

        recipe = Recipe(
            meal_id="54321",
            name="Test Chicken Recipe",
            ingredients_json='[{"name": "Chicken"}]'
        )

        db.session.add_all([user, recipe])
        db.session.commit()

        recipe_id = recipe.id
        user_id = user.id

    client.post(
        "/auth/login",
        data={
            "email": "save@example.com",
            "password": "TestPassword123!"
        }
    )

    response = client.post(
        f"/pantry/recipe/{'54321'}/save",
        follow_redirects=True
    )

    assert response.status_code == 200

    with app.app_context():
        saved = SavedRecipe.query.filter_by(
            user_id=user_id,
            recipe_id=recipe_id
        ).first()

def test_cannot_save_duplicate_recipe(client, app):
    """Test that a user cannot save the same recipe twice."""

    from app.models import User, Recipe, SavedRecipe
    from app.extensions import db

    with app.app_context():
        user = User(
            username="duplicateuser",
            email="duplicate@example.com"
        )
        user.set_password("TestPassword123!")

        recipe = Recipe(
            meal_id="67890",
            name="Duplicate Test Recipe",
            ingredients_json='[{"name": "Chicken"}]'
        )

        db.session.add_all([user, recipe])
        db.session.commit()

        user_id = user.id

    client.post(
        "/auth/login",
        data={
            "email": "duplicate@example.com",
            "password": "TestPassword123!"
        }
    )

    # Attempt to save the same recipe twice.
    client.post("/pantry/recipe/67890/save")
    response = client.post(
        "/pantry/recipe/67890/save",
        follow_redirects=True
    )

    assert response.status_code == 200

    with app.app_context():
        saved_count = SavedRecipe.query.filter_by(
            user_id=user_id
        ).count()

        assert saved_count == 1

def test_mark_recipe_as_cooked(client, app):
    """Test that a user can mark a saved recipe as cooked."""

    from app.models import User, Recipe, SavedRecipe
    from app.extensions import db

    with app.app_context():
        user = User(
            username="cookeduser",
            email="cooked@example.com"
        )
        user.set_password("TestPassword123!")

        recipe = Recipe(
            meal_id="98765",
            name="Cooked Test Recipe",
            ingredients_json='[{"name": "Chicken"}]'
        )

        db.session.add_all([user, recipe])
        db.session.commit()

        user_id = user.id
        recipe_id = recipe.id

        saved_recipe = SavedRecipe(
            user_id=user_id,
            recipe_id=recipe_id
        )
        db.session.add(saved_recipe)
        db.session.commit()

        saved_recipe_id = saved_recipe.id

    client.post(
        "/auth/login",
        data={
            "email": "cooked@example.com",
            "password": "TestPassword123!"
        }
    )

    response = client.post(
    f"/pantry/saved/cooked/{saved_recipe_id}",
    follow_redirects=True
    )

    assert response.status_code == 200

    with app.app_context():
        saved = db.session.get(SavedRecipe, saved_recipe_id)

        assert saved.cooked is True
        assert saved.date_cooked is not None

def test_rate_saved_recipe(client, app):
    """Test that a user can rate a cooked saved recipe."""

    from app.models import User, Recipe, SavedRecipe
    from app.extensions import db

    with app.app_context():
        user = User(
            username="ratinguser",
            email="rating@example.com"
        )
        user.set_password("TestPassword123!")

        recipe = Recipe(
            meal_id="11223",
            name="Rating Test Recipe",
            ingredients_json='[{"name": "Chicken"}]'
        )

        db.session.add_all([user, recipe])
        db.session.commit()

        user_id = user.id
        recipe_id = recipe.id

        saved_recipe = SavedRecipe(
            user_id=user_id,
            recipe_id=recipe_id,
            cooked=True
        )
        db.session.add(saved_recipe)
        db.session.commit()

        saved_recipe_id = saved_recipe.id

    client.post(
        "/auth/login",
        data={
            "email": "rating@example.com",
            "password": "TestPassword123!"
        }
    )

    response = client.post(
        f"/pantry/saved/rate/{saved_recipe_id}",
        data={"rating": "5"},
        follow_redirects=True
    )

    assert response.status_code == 200

    with app.app_context():
        saved = db.session.get(SavedRecipe, saved_recipe_id)

        assert saved.rating == 5

def test_reject_invalid_recipe_rating(client, app):
    """Test that ratings outside 1-5 are rejected."""

    from app.models import User, Recipe, SavedRecipe
    from app.extensions import db

    with app.app_context():
        user = User(
            username="invalidratinguser",
            email="invalidrating@example.com"
        )
        user.set_password("TestPassword123!")

        recipe = Recipe(
            meal_id="44556",
            name="Invalid Rating Test",
            ingredients_json='[{"name": "Chicken"}]'
        )

        db.session.add_all([user, recipe])
        db.session.commit()

        user_id = user.id
        recipe_id = recipe.id

        saved_recipe = SavedRecipe(
            user_id=user_id,
            recipe_id=recipe_id,
            cooked=True
        )
        db.session.add(saved_recipe)
        db.session.commit()

        saved_recipe_id = saved_recipe.id

    client.post(
        "/auth/login",
        data={
            "email": "invalidrating@example.com",
            "password": "TestPassword123!"
        }
    )

    response = client.post(
        f"/pantry/saved/rate/{saved_recipe_id}",
        data={"rating": "6"},
        follow_redirects=True
    )

    assert response.status_code == 200
    assert b"Please select a rating between 1 and 5 stars." in response.data

    with app.app_context():
        saved = db.session.get(SavedRecipe, saved_recipe_id)
        assert saved.rating is None

def test_cannot_rate_recipe_before_cooking(client, app):
    """Test that users cannot rate a recipe before cooking it."""

    from app.models import User, Recipe, SavedRecipe
    from app.extensions import db

    with app.app_context():
        user = User(
            username="notcookeduser",
            email="notcooked@example.com"
        )
        user.set_password("TestPassword123!")

        recipe = Recipe(
            meal_id="77889",
            name="Not Cooked Recipe",
            ingredients_json='[{"name": "Chicken"}]'
        )

        db.session.add_all([user, recipe])
        db.session.commit()

        user_id = user.id
        recipe_id = recipe.id

        saved_recipe = SavedRecipe(
            user_id=user_id,
            recipe_id=recipe_id,
            cooked=False
        )
        db.session.add(saved_recipe)
        db.session.commit()

        saved_recipe_id = saved_recipe.id

    client.post(
        "/auth/login",
        data={
            "email": "notcooked@example.com",
            "password": "TestPassword123!"
        }
    )

    response = client.post(
        f"/pantry/saved/rate/{saved_recipe_id}",
        data={"rating": "5"},
        follow_redirects=True
    )

    assert response.status_code == 200
    assert b"You must mark this recipe as cooked before rating it." in response.data

    with app.app_context():
        saved = db.session.get(SavedRecipe, saved_recipe_id)
        assert saved.rating is None

def test_save_recipe_notes(client, app):
    """Test that a user can save personal notes for a recipe."""

    from app.models import User, Recipe, SavedRecipe
    from app.extensions import db

    with app.app_context():
        user = User(
            username="notesuser",
            email="notes@example.com"
        )
        user.set_password("TestPassword123!")

        recipe = Recipe(
            meal_id="33445",
            name="Notes Test Recipe",
            ingredients_json='[{"name": "Chicken"}]'
        )

        db.session.add_all([user, recipe])
        db.session.commit()

        user_id = user.id
        recipe_id = recipe.id

        saved_recipe = SavedRecipe(
            user_id=user_id,
            recipe_id=recipe_id
        )
        db.session.add(saved_recipe)
        db.session.commit()

        saved_recipe_id = saved_recipe.id

    client.post(
        "/auth/login",
        data={
            "email": "notes@example.com",
            "password": "TestPassword123!"
        }
    )

    response = client.post(
        f"/pantry/saved/notes/{saved_recipe_id}",
        data={"notes": "  Great recipe! Add extra garlic.  "},
        follow_redirects=True
    )

    assert response.status_code == 200

    with app.app_context():
        saved = db.session.get(SavedRecipe, saved_recipe_id)

        assert saved.notes == "Great recipe! Add extra garlic."

def test_cannot_delete_another_users_saved_recipe(client, app):
    """Test that a user cannot delete another user's saved recipe."""

    from app.models import User, Recipe, SavedRecipe
    from app.extensions import db

    with app.app_context():
        # Create two users.
        user_a = User(
            username="deleteusera",
            email="deletea@example.com"
        )
        user_a.set_password("TestPassword123!")

        user_b = User(
            username="deleteuserb",
            email="deleteb@example.com"
        )
        user_b.set_password("TestPassword123!")

        recipe = Recipe(
            meal_id="44556",
            name="Ownership Test Recipe",
            ingredients_json='[{"name": "Chicken"}]'
        )

        db.session.add_all([user_a, user_b, recipe])
        db.session.commit()

        # Save the recipe under User B's account.
        saved_recipe = SavedRecipe(
            user_id=user_b.id,
            recipe_id=recipe.id
        )
        db.session.add(saved_recipe)
        db.session.commit()

        saved_recipe_id = saved_recipe.id

    # Log in as User A.
    client.post(
        "/auth/login",
        data={
            "email": "deletea@example.com",
            "password": "TestPassword123!"
        }
    )

    # Attempt to delete User B's saved recipe.
    response = client.post(
        f"/pantry/saved/delete/{saved_recipe_id}"
    )

    assert response.status_code == 404

    # Verify the saved recipe still exists.
    with app.app_context():
        saved = db.session.get(SavedRecipe, saved_recipe_id)
        assert saved is not None

def test_delete_own_saved_recipe(client, app):
    """Test that a user can delete their own saved recipe."""

    from app.models import User, Recipe, SavedRecipe
    from app.extensions import db

    with app.app_context():
        user = User(
            username="owndeleteuser",
            email="owndelete@example.com"
        )
        user.set_password("TestPassword123!")

        recipe = Recipe(
            meal_id="55667",
            name="Delete My Recipe",
            ingredients_json='[{"name": "Chicken"}]'
        )

        db.session.add_all([user, recipe])
        db.session.commit()

        saved_recipe = SavedRecipe(
            user_id=user.id,
            recipe_id=recipe.id
        )
        db.session.add(saved_recipe)
        db.session.commit()

        saved_recipe_id = saved_recipe.id

    client.post(
        "/auth/login",
        data={
            "email": "owndelete@example.com",
            "password": "TestPassword123!"
        }
    )

    response = client.post(
        f"/pantry/saved/delete/{saved_recipe_id}",
        follow_redirects=True
    )

    assert response.status_code == 200

    with app.app_context():
        saved = db.session.get(SavedRecipe, saved_recipe_id)
        assert saved is None

def test_save_recipe_from_api_data(app):
    """Test that API recipe data is saved to the database."""

    from app.extensions import db
    from app.models import Recipe
    from app.recipe_service import save_recipe

    meal = {
        "idMeal": "98765",
        "strMeal": "Test Chicken Dinner",
        "strCategory": "Chicken",
        "strArea": "American",
        "strMealThumb": "https://example.com/chicken.jpg",
        "strInstructions": "Cook the chicken.",
        "strIngredient1": "Chicken",
        "strMeasure1": "1 lb",
        "strIngredient2": "Garlic",
        "strMeasure2": "2 cloves",
    }

    with app.app_context():
        recipe = save_recipe(meal)

        assert recipe is not None
        assert recipe.meal_id == "98765"
        assert recipe.name == "Test Chicken Dinner"
        assert recipe.category == "Chicken"
        assert recipe.cuisine == "American"
        assert recipe.image_url == "https://example.com/chicken.jpg"

        saved_recipe = db.session.get(Recipe, recipe.id)

        assert saved_recipe is not None
        assert saved_recipe.ingredients == [
            {"name": "Chicken", "measure": "1 lb"},
            {"name": "Garlic", "measure": "2 cloves"},
        ]

def test_save_recipe_does_not_create_duplicates(app):
    """Test that saving an existing recipe does not create a duplicate."""

    from app.extensions import db
    from app.models import Recipe
    from app.recipe_service import save_recipe

    meal = {
        "idMeal": "98766",
        "strMeal": "Duplicate Test Recipe",
        "strCategory": "Seafood",
        "strArea": "British",
        "strInstructions": "Cook the fish.",
        "strIngredient1": "Fish",
        "strMeasure1": "1 lb",
    }

    with app.app_context():
        first_recipe = save_recipe(meal)
        second_recipe = save_recipe(meal)

        assert first_recipe.id == second_recipe.id

        recipe_count = Recipe.query.filter_by(
            meal_id="98766"
        ).count()

        assert recipe_count == 1

def test_search_and_cache_recipes(app, monkeypatch):
    """Test that API search results are retrieved and cached."""

    from app.extensions import db
    from app.models import Recipe
    from app import recipe_service

    search_result = [
        {"idMeal": "77777", "strMeal": "Cached Chicken"}
    ]

    meal_details = {
        "idMeal": "77777",
        "strMeal": "Cached Chicken",
        "strCategory": "Chicken",
        "strArea": "American",
        "strInstructions": "Cook the chicken.",
        "strIngredient1": "Chicken",
        "strMeasure1": "1 lb",
    }

    monkeypatch.setattr(
        recipe_service,
        "filter_by_ingredient",
        lambda ingredient: search_result
    )

    monkeypatch.setattr(
        recipe_service,
        "get_meal_details",
        lambda meal_id: meal_details
    )

    with app.app_context():
        recipes = recipe_service.search_and_cache_recipes("chicken")

        assert len(recipes) == 1
        assert recipes[0].meal_id == "77777"
        assert recipes[0].name == "Cached Chicken"

        cached = Recipe.query.filter_by(meal_id="77777").first()

        assert cached is not None
        assert cached.ingredients[0]["name"] == "Chicken"

def test_search_pantry_recipes_removes_duplicates(app, monkeypatch):
    """Test that duplicate recipes from ingredient searches are removed."""

    from app.extensions import db
    from app.models import User, PantryItem, Recipe
    from app import recipe_service

    with app.app_context():
        user = User(
            username="pantrysearchuser",
            email="pantrysearch@example.com"
        )
        user.set_password("TestPassword123!")
        db.session.add(user)
        db.session.commit()

        user_id = user.id

        db.session.add_all([
            PantryItem(
                name="Chicken",
                quantity=1,
                unit="lb",
                user_id=user_id
            ),
            PantryItem(
                name="Eggs",
                quantity=12,
                unit="pieces",
                user_id=user_id
            )
        ])
        db.session.commit()

        chicken_recipe = Recipe(
            meal_id="88888",
            name="Chicken and Eggs",
            ingredients_json='[{"name": "Chicken"}, {"name": "Eggs"}]'
        )
        db.session.add(chicken_recipe)
        db.session.commit()

        def fake_search(ingredient):
            return [chicken_recipe]

        monkeypatch.setattr(
            recipe_service,
            "search_and_cache_recipes",
            fake_search
        )

        recipes = recipe_service.search_pantry_recipes(user_id)

        assert len(recipes) == 1
        assert recipes[0].meal_id == "88888"

def test_get_cached_recipes_sorted_alphabetically(app):
    """Test that cached recipes are returned alphabetically."""

    from app.extensions import db
    from app.models import Recipe
    from app.recipe_service import get_cached_recipes

    with app.app_context():
        recipes = [
            Recipe(
                meal_id="901",
                name="Zucchini Soup",
                ingredients_json="[]"
            ),
            Recipe(
                meal_id="902",
                name="Apple Pie",
                ingredients_json="[]"
            ),
            Recipe(
                meal_id="903",
                name="Chicken Salad",
                ingredients_json="[]"
            )
        ]

        db.session.add_all(recipes)
        db.session.commit()

        cached_recipes = get_cached_recipes()

        names = [recipe.name for recipe in cached_recipes]

        assert names == [
            "Apple Pie",
            "Chicken Salad",
            "Zucchini Soup"
        ]