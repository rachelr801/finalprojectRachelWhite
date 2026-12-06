# INF601 - Advanced Programming in Python
# Rachel White
# Final Project

import requests

from app import create_app
from app.meal_api import (
    filter_by_ingredient,
    get_meal_details,
    extract_ingredients
)


app = create_app()


with app.app_context():

    try:
        # Search for recipes containing chicken
        print("Searching TheMealDB for chicken recipes...\n")

        meals = filter_by_ingredient("chicken")

        if not meals:
            print("No recipes found.")
        else:
            print(f"Found {len(meals)} recipes.\n")

            # Display the first five recipes
            for meal in meals[:5]:
                print("Recipe:", meal["strMeal"])
                print("Meal ID:", meal["idMeal"])
                print("Image:", meal["strMealThumb"])
                print("-" * 40)

            # Retrieve full details for the first recipe
            first_meal = meals[0]

            print("\nRetrieving full recipe details...\n")

            details = get_meal_details(first_meal["idMeal"])

            if details:
                print("Recipe:", details["strMeal"])
                print("Category:", details["strCategory"])
                print("Cuisine:", details["strArea"])

                print("\nInstructions:")
                print(details["strInstructions"][:500])

                # Extract ingredients into a Python list
                ingredients = extract_ingredients(details)

                print("\nIngredients:")

                for ingredient in ingredients:
                    print(
                        f"{ingredient['name']} - "
                        f"{ingredient['measure']}"
                    )

        print("\nTheMealDB API test completed!")

    except requests.RequestException as error:
        print("API request failed:", error)

    except ValueError as error:
        print("Could not process API response:", error)