
# INF601 - Advanced Programming in Python
# Rachel White
# Final Project

from datetime import date, timedelta

from app.models import PantryItem, Recipe


def normalize_ingredient(name):
    """Normalize an ingredient name for comparison."""

    return name.strip().lower()


def ingredients_match(pantry_name, recipe_name):
    """Check whether a pantry item matches a recipe ingredient."""

    pantry_name = normalize_ingredient(pantry_name)
    recipe_name = normalize_ingredient(recipe_name)

    if not pantry_name or not recipe_name:
        return False

    # Exact match
    if pantry_name == recipe_name:
        return True

    # Allow simple singular/plural matches, such as egg and eggs
    if pantry_name.rstrip("s") == recipe_name.rstrip("s"):
        return True

    return False


def calculate_recipe_score(recipe, pantry_items):
    """
    Calculate a recipe score based on matching pantry ingredients.

    Ingredients expiring soon receive more points.
    Already-expired items are not counted.
    """

    score = 0
    matched_ingredients = []

    today = date.today()
    soon = today + timedelta(days=3)

    recipe_ingredients = recipe.ingredients

    for item in pantry_items:

        # Skip items without a name
        if not item.name:
            continue

        # Skip food that has already expired
        if item.expiration_date and item.expiration_date < today:
            continue

        for ingredient in recipe_ingredients:
            recipe_name = ingredient.get("name", "")

            if ingredients_match(item.name, recipe_name):

                if item.expiration_date:
                    if item.expiration_date <= soon:
                        score += 10
                    else:
                        score += 5
                else:
                    score += 2

                matched_ingredients.append(item.name)
                break

    return score, matched_ingredients


def get_recipe_recommendations(user_id):
    """Return recipes ranked by how well they use pantry ingredients."""

    pantry_items = PantryItem.query.filter_by(user_id=user_id).all()

    recipes = Recipe.query.all()

    recommendations = []

    for recipe in recipes:
        score, matched_ingredients = calculate_recipe_score(
            recipe,
            pantry_items
        )

        if score > 0:
            recommendations.append({
                "recipe": recipe,
                "score": score,
                "matched_ingredients": matched_ingredients
            })

    # Highest-scoring recipes appear first
    recommendations.sort(
        key=lambda recommendation: recommendation["score"],
        reverse=True
    )

    return recommendations
