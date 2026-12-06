
print("Recipe service test is starting...", flush=True)

from app import create_app
from app.recipe_service import (
    search_and_cache_recipes,
    get_cached_recipes
)

app = create_app()

with app.app_context():

    print("Searching TheMealDB for chicken recipes...\n", flush=True)

    recipes = search_and_cache_recipes("chicken")

    print(f"\nRecipes found and cached: {len(recipes)}")

    for recipe in recipes:
        print(f"- {recipe.name} ({recipe.cuisine})")

    print("\nRecipes currently stored in SQLite:")

    cached = get_cached_recipes()

    for recipe in cached:
        print(f"- {recipe.name}")

    print(f"\nTotal cached recipes: {len(cached)}")
