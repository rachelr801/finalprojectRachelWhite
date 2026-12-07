import os
import requests
from dotenv import load_dotenv

load_dotenv()

API_URL = os.getenv("PANTRY_API_URL")
API_TOKEN = os.getenv("PANTRY_API_TOKEN")

headers = {
    "Authorization": f"Bearer {API_TOKEN}"
}

endpoints = [
    "/api/v1/pantry",
    "/api/v1/expiring",
    "/api/v1/recipes/search",
    "/api/v1/saved-recipes",
    "/api/v1/recipes/52818"
]

for endpoint in endpoints:
    response = requests.get(
        f"{API_URL}{endpoint}",
        headers=headers
    )

    print(f"\nEndpoint: {endpoint}")
    print(f"Status: {response.status_code}")