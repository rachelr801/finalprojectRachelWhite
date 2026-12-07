
# INF601 - Advanced Programming in Python
# Rachel White
# Final Project

import json
from datetime import datetime, timezone

from app.extensions import db
from app.models import PantryItem, Recipe
from app.meal_api import (
    filter_by_ingredient,
    get_meal_details,
    extract_ingredients
)


def save_recipe(meal):
    """Save a recipe from TheMealDB to the local database."""

    meal_id = meal.get("idMeal")

    if not meal_id:
        return None

    recipe = Recipe.query.filter_by(meal_id=meal_id).first()

    if recipe:
        # Refresh ingredient data if it is missing
        if not recipe.ingredients:
            recipe.ingredients_json = json.dumps(
                extract_ingredients(meal)
            )
            db.session.commit()

        return recipe

    recipe = Recipe(
        meal_id=meal_id,
        name=meal.get("strMeal", "Unknown Recipe"),
        category=meal.get("strCategory"),
        cuisine=meal.get("strArea"),
        image_url=meal.get("strMealThumb"),
        instructions=meal.get("strInstructions"),
        ingredients_json=json.dumps(extract_ingredients(meal)),
        date_cached=datetime.now(timezone.utc)
    )

    db.session.add(recipe)
    db.session.commit()

    return recipe


def search_and_cache_recipes(ingredient):
    """Search TheMealDB and cache complete recipe details."""

    print(f"Requesting recipes for: {ingredient}", flush=True)

    meals = filter_by_ingredient(ingredient)

    print(f"API returned {len(meals)} recipes.", flush=True)

    cached_recipes = []

    # Limit each ingredient search to five recipes for now
    for meal in meals[:5]:
        meal_id = meal.get("idMeal")

        if not meal_id:
            continue

        recipe = Recipe.query.filter_by(meal_id=meal_id).first()

        if recipe:
            if not recipe.ingredients:
                print(
                    f"Refreshing ingredient data: {recipe.name}",
                    flush=True
                )

                details = get_meal_details(meal_id)

                if details:
                    recipe.ingredients_json = json.dumps(
                        extract_ingredients(details)
                    )
                    db.session.commit()
            else:
                print(f"Already cached: {recipe.name}", flush=True)

            cached_recipes.append(recipe)
            continue

        print(f"Retrieving details for meal ID: {meal_id}", flush=True)

        details = get_meal_details(meal_id)

        if details:
            recipe = save_recipe(details)

            if recipe:
                print(f"Saved: {recipe.name}", flush=True)
                cached_recipes.append(recipe)

    return cached_recipes


def search_pantry_recipes(user_id):
    """
    Search TheMealDB for recipes using every ingredient
    currently in the user's pantry.
    """

    pantry_items = PantryItem.query.filter_by(
        user_id=user_id
    ).all()

    # Remove duplicate ingredient names
    ingredients = sorted({
        item.name.strip().lower()
        for item in pantry_items
        if item.name and item.name.strip()
    })

    print(f"Found {len(ingredients)} unique pantry ingredients.")

    all_recipes = {}

    for ingredient in ingredients:
        print(f"\nSearching pantry ingredient: {ingredient}")

        recipes = search_and_cache_recipes(ingredient)

        for recipe in recipes:
            all_recipes[recipe.meal_id] = recipe

    print(
        f"\nTotal unique recipes found: {len(all_recipes)}"
    )

    return list(all_recipes.values())


def get_cached_recipes():
    """Return all recipes currently stored in the database."""

    return Recipe.query.order_by(Recipe.name.asc()).all()
