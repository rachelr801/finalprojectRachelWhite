# INF601 - Advanced Programming in Python
# Rachel White
# Final Project

import requests

from flask import current_app


def get_api_url():
    """Build the TheMealDB API base URL."""

    api_key = current_app.config["THEMEALDB_API_KEY"]
    base_url = current_app.config["THEMEALDB_BASE_URL"]

    return f"{base_url}/{api_key}"


def filter_by_ingredient(ingredient):
    """
    Find meals that contain a specific ingredient.

    Returns a list of matching meals.
    """

    ingredient = ingredient.strip()

    if not ingredient:
        return []

    url = f"{get_api_url()}/filter.php"

    response = requests.get(
        url,
        params={"i": ingredient},
        timeout=15
    )

    response.raise_for_status()

    data = response.json()

    return data.get("meals") or []


def get_meal_details(meal_id):
    """
    Retrieve complete recipe information using a meal ID.

    Returns a meal dictionary or None if it isn't found.
    """

    url = f"{get_api_url()}/lookup.php"

    response = requests.get(
        url,
        params={"i": meal_id},
        timeout=15
    )

    response.raise_for_status()

    data = response.json()
    meals = data.get("meals") or []

    if not meals:
        return None

    return meals[0]


def extract_ingredients(meal):
    """
    Extract ingredient names and measurements
    from a complete TheMealDB recipe response.
    """

    ingredients = []

    for number in range(1, 21):
        ingredient = meal.get(f"strIngredient{number}")
        measure = meal.get(f"strMeasure{number}")

        if ingredient and ingredient.strip():
            ingredients.append({
                "name": ingredient.strip(),
                "measure": (measure or "").strip()
            })

    return ingredients