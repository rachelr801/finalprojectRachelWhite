
# INF601 - Advanced Programming in Python
# Rachel White
# Final Project

from app import create_app
from app.models import User
from app.recipe_service import search_pantry_recipes


app = create_app()

with app.app_context():

    # Find the test user
    user = User.query.filter_by(username="testuser").first()

    if user is None:
        print("Test user not found. Run test_database.py first.")

    else:
        print(f"Searching recipes for {user.username}...\n")

        try:
            recipes = search_pantry_recipes(user.id)

            print("\nRecipes found:")

            for recipe in recipes:
                print(f"- {recipe.name} ({recipe.cuisine})")

            print(f"\nTotal recipes found: {len(recipes)}")

        except Exception as error:
            print(f"Recipe search failed: {error}")
