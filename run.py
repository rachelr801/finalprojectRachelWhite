# INF601 - Advanced Programming in Python
# Rachel White
# Final Project

from app import create_app

app = create_app()

if __name__ == "__main__":
    app.run(debug=True)