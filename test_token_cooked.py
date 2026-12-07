import os
import requests
from dotenv import load_dotenv

load_dotenv()

API_URL = os.getenv("PANTRY_API_URL")
API_TOKEN = os.getenv("PANTRY_API_TOKEN")

headers = {
    "Authorization": f"Bearer {API_TOKEN}"
}

saved_recipe_id = 1

response = requests.post(
    f"{API_URL}/api/v1/saved-recipes/{saved_recipe_id}/cooked",
    headers=headers
)

print("Status:", response.status_code)
print("Response:", response.json())