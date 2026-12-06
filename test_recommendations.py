
# INF601 - Advanced Programming in Python
# Rachel White
# Final Project

from app import create_app
from app.models import User
from app.recipe_service import search_pantry_recipes
from app.recommendations import get_recipe_recommendations


app = create_app()

with app.app_context():

    user = User.query.filter_by(username="testuser").first()

    if user is None:
        print("Test user not found. Run test_database.py first.")

    else:
        print(f"Finding recipes for {user.username}...\n")

        # Search TheMealDB using the user's pantry ingredients
        search_pantry_recipes(user.id)

        # Generate ranked recommendations
        recommendations = get_recipe_recommendations(user.id)

        print("\nRecommended recipes:\n")

        if not recommendations:
            print("No matching recipes found.")

        else:
            for recommendation in recommendations:
                recipe = recommendation["recipe"]
                score = recommendation["score"]
                matched = recommendation["matched_ingredients"]

                print(f"Recipe: {recipe.name}")
                print(f"Cuisine: {recipe.cuisine or 'Not specified'}")
                print(f"Score: {score}")
                print(f"Matching pantry items: {', '.join(matched)}")
                print("-" * 40)

        print(
            f"\nTotal recommendations: {len(recommendations)}"
        )
