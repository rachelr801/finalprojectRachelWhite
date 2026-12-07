import os
import requests
from dotenv import load_dotenv

load_dotenv()

API_URL = os.getenv("PANTRY_API_URL")
API_TOKEN = os.getenv("PANTRY_API_TOKEN")

headers = {
    "Authorization": f"Bearer {API_TOKEN}"
}

item = {
    "name": "MCP Test Bananas",
    "quantity": 3,
    "unit": "each",
    "location": "pantry",
    "category": "Fruits",
    "expiration_date": "2026-12-12",
    "notes": "Testing Bearer token authentication"
}

response = requests.post(
    f"{API_URL}/api/v1/pantry",
    headers=headers,
    json=item
)

print("Status:", response.status_code)
print("Response:", response.json())
