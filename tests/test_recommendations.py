# INF601 - Advanced Programming in Python
# Rachel White
# Final Project

from datetime import date, timedelta

from app.models import PantryItem, Recipe
from app.recommendations import calculate_recipe_score
from app.recommendations import ingredients_match


def test_recipe_score_prioritizes_expiring_ingredients():
    """Test that soon-to-expire ingredients receive more points."""

    today = date.today()

    recipe = Recipe(
        meal_id="12345",
        name="Chicken and Eggs",
        ingredients_json='[{"name": "Chicken"}, {"name": "Eggs"}, {"name": "Spinach"}        ]'
    )

    pantry_items = [
        PantryItem(
            name="Chicken",
            quantity=1,
            unit="lb",
            expiration_date=today + timedelta(days=2)
        ),
        PantryItem(
            name="Egg",
            quantity=12,
            unit="pieces",
            expiration_date=today + timedelta(days=10)
        ),
        PantryItem(
            name="Spinach",
            quantity=1,
            unit="bag",
            expiration_date=today - timedelta(days=1)
        )
    ]

    score, matched_ingredients = calculate_recipe_score(
        recipe,
        pantry_items
    )

    assert score == 15
    assert matched_ingredients == ["Chicken", "Egg"]

def test_ingredients_match_exact():
    assert ingredients_match("Chicken", "Chicken")


def test_ingredients_match_case_insensitive():
    assert ingredients_match("CHICKEN", "chicken")


def test_ingredients_match_singular_plural():
    assert ingredients_match("Egg", "Eggs")


def test_ingredients_do_not_match_different_names():
    assert not ingredients_match("Chicken", "Beef")


def test_ingredients_do_not_match_empty_names():
    assert not ingredients_match("", "Chicken")

def test_recommendations_are_sorted_by_score(client, app):
    """Test that recipes with higher scores appear first."""

    from datetime import date, timedelta
    from app.models import User, PantryItem, Recipe
    from app.extensions import db
    from app.recommendations import get_recipe_recommendations

    with app.app_context():
        user = User(
            username="rankuser",
            email="rank@example.com"
        )
        user.set_password("TestPassword123!")
        db.session.add(user)
        db.session.commit()

        chicken = PantryItem(
            name="Chicken",
            quantity=1,
            unit="lb",
            location="fridge",
            category="Meat",
            expiration_date=date.today() + timedelta(days=2),
            user_id=user.id
        )

        eggs = PantryItem(
            name="Eggs",
            quantity=12,
            unit="pieces",
            location="fridge",
            category="Other",
            expiration_date=date.today() + timedelta(days=10),
            user_id=user.id
        )

        low_recipe = Recipe(
            meal_id="100",
            name="Chicken Salad",
            ingredients_json='[{"name": "Chicken"}]'
        )

        high_recipe = Recipe(
            meal_id="200",
            name="Chicken and Eggs",
            ingredients_json='[{"name": "Chicken"}, {"name": "Eggs"}]'
        )

        db.session.add_all([chicken, eggs, low_recipe, high_recipe])
        db.session.commit()

        recommendations = get_recipe_recommendations(user.id)

        assert len(recommendations) == 2

        assert recommendations[0]["recipe"].name == "Chicken and Eggs"
        assert recommendations[0]["score"] == 15

        assert recommendations[1]["recipe"].name == "Chicken Salad"
        assert recommendations[1]["score"] == 10

def test_expired_ingredients_do_not_increase_recipe_score():
    """Test that expired pantry ingredients are ignored."""

    today = date.today()

    recipe = Recipe(
        meal_id="300",
        name="Spinach Salad",
        ingredients_json='[{"name": "Spinach"}]'
    )

    pantry_items = [
        PantryItem(
            name="Spinach",
            quantity=1,
            unit="bag",
            expiration_date=today - timedelta(days=1)
        )
    ]

    score, matched_ingredients = calculate_recipe_score(
        recipe,
        pantry_items
    )

    assert score == 0
    assert matched_ingredients == []