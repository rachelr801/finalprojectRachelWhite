from app import create_app

app = create_app()

with app.test_client() as client:
    response = client.post(
    "/auth/login",
    data={
        "email": "pinkcupcake801@gmail.com",
        "password": "asHton14!"
    },
    follow_redirects=False
)

    print("Login status:", response.status_code)
    print("Login redirect:", response.location)

    response = client.get("/pantry/")
    print("Pantry status:", response.status_code)

    response = client.post(
        "/api/v1/saved-recipes/1/cooked"
    )

    print("API status:", response.status_code)
    print("API response:", response.get_json())

    response = client.post(
    "/api/v1/pantry",
    json={
        "name": "API Test Apples",
        "quantity": 3,
        "unit": "each",
        "location": "fridge",
        "category": "Fruits",
        "expiration_date": "2026-12-10",
        "notes": "Added through the API"
    }
)

print("Add item status:", response.status_code)
print("Add item response:", response.get_json())