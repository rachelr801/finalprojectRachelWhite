import requests

session = requests.Session()

email = input("Email: ")
password = input("Password: ")

# Log in
login_response = session.post(
    "http://127.0.0.1:5000/auth/login",
    data={
        "email": email,
        "password": password
    },
    allow_redirects=True
)

print("Login status:", login_response.status_code)
print("Login page:", login_response.url)

# Generate API token
token_response = session.post(
    "http://127.0.0.1:5000/api/v1/token"
)

print("Token status:", token_response.status_code)
print("Token response:", token_response.json())