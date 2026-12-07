# INF601 - Advanced Programming in Python
# Rachel White
# Final Project

from fastmcp import FastMCP
import os
import httpx
from dotenv import load_dotenv

load_dotenv()

mcp = FastMCP("Pantry to Recipe")

API_URL = os.getenv("PANTRY_API_URL")
API_TOKEN = os.getenv("PANTRY_API_TOKEN")

HEADERS = {
    "Authorization": f"Bearer {API_TOKEN}"
}

# search_recipes can chain several TheMealDB lookups on the server side,
# which can take longer than httpx's 5-second default.
TIMEOUT = 30.0

@mcp.tool()
async def get_pantry_items():
    """Get all pantry items for the authenticated user."""

    async with httpx.AsyncClient(timeout=TIMEOUT) as client:
        response = await client.get(
            f"{API_URL}/api/v1/pantry",
            headers=HEADERS
        )

        response.raise_for_status()

        return response.json()

@mcp.tool()
async def get_expiring_items():
    """Get pantry items that are approaching their expiration dates."""

    async with httpx.AsyncClient(timeout=TIMEOUT) as client:
        response = await client.get(
            f"{API_URL}/api/v1/expiring",
            headers=HEADERS
        )

        response.raise_for_status()

        return response.json()

@mcp.tool()
async def search_recipes():
    """Find recipes based on the user's pantry ingredients."""

    async with httpx.AsyncClient(timeout=TIMEOUT) as client:
        response = await client.get(
            f"{API_URL}/api/v1/recipes/search",
            headers=HEADERS
        )

        response.raise_for_status()

        return response.json()

@mcp.tool()
async def get_recipe_details(meal_id: str):
    """Get detailed information about a recipe."""

    async with httpx.AsyncClient(timeout=TIMEOUT) as client:
        response = await client.get(
            f"{API_URL}/api/v1/recipes/{meal_id}",
            headers=HEADERS
        )

        response.raise_for_status()

        return response.json()

@mcp.tool()
async def get_saved_recipes():
    """Get the user's saved recipes."""

    async with httpx.AsyncClient(timeout=TIMEOUT) as client:
        response = await client.get(
            f"{API_URL}/api/v1/saved-recipes",
            headers=HEADERS
        )

        response.raise_for_status()

        return response.json()

@mcp.tool()
async def mark_recipe_cooked(saved_recipe_id: int):
    """Mark a saved recipe as cooked."""

    async with httpx.AsyncClient(timeout=TIMEOUT) as client:
        response = await client.post(
            f"{API_URL}/api/v1/saved-recipes/{saved_recipe_id}/cooked",
            headers=HEADERS
        )

        response.raise_for_status()

        return response.json()

@mcp.tool()
async def add_pantry_item(
    name: str,
    quantity: float,
    unit: str,
    location: str,
    category: str,
    expiration_date: str,
    notes: str = ""
):
    """Add a new food item to the user's pantry."""

    item = {
        "name": name,
        "quantity": quantity,
        "unit": unit,
        "location": location,
        "category": category,
        "expiration_date": expiration_date,
        "notes": notes
    }

    async with httpx.AsyncClient(timeout=TIMEOUT) as client:
        response = await client.post(
            f"{API_URL}/api/v1/pantry",
            headers=HEADERS,
            json=item
        )

        response.raise_for_status()

        return response.json()

if __name__ == "__main__":
    mcp.run()