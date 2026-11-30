# INF601 - Advanced Programming in Python
# Rachel White
# Final Project

import requests

BASE_URL = "https://www.themealdb.com/api/json/v1/1"

def search_by_ingredient(ingredient):
    url = f"{BASE_URL}/filter.php"

    response = requests.get(
        url,
        params={"i": ingredient},
        timeout=10
    )

    response.raise_for_status()

    data = response.json()

    return data.get("meals") or []

def get_recipe_details(meal_id):
    url = f"{BASE_URL}/lookup.php"

    response = requests.get(
        url,
        params={"i": meal_id},
        timeout=10
    )

    response.raise_for_status()

    data = response.json()
    meals = data.get("meals")

    if not meals:
        return None

    return meals[0]