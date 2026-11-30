# INF601 - Advanced Programming in Python
# Rachel White
# Final Project

from flask import Blueprint, render_template_string

main = Blueprint("main", __name__)

@main.route("/")
def home():
    return render_template_string("""
        <!DOCTYPE html>
        <html lang="en">
        <head>
            <meta charset="UTF-8">
            <meta name="viewport" content="width=device-width, initial-scale=1.0">
            <title>Pantry to Recipe</title>
        </head>
        <body>
            <h1>Pantry to Recipe</h1>

            <p>Welcome to Pantry to Recipe!</p>

            <p>
                Track your pantry and fridge items, keep an eye on expiration
                dates, and discover recipes using ingredients you already have.
            </p>

            <h2>Coming Soon</h2>
            <ul>
                <li>Manage pantry and fridge items</li>
                <li>Track expiration dates</li>
                <li>Find recipes using ingredients you have</li>
                <li>Reduce food waste</li>
            </ul>
        </body>
        </html>
    """)