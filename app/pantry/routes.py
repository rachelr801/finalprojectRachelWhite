# INF601 - Advanced Programming in Python
# Rachel White
# Final Project

from flask import Blueprint, render_template_string

pantry = Blueprint("pantry", __name__, url_prefix="/pantry")

@pantry.route("/")
def index():
    return render_template_string("""
        <!DOCTYPE html>
        <html lang="en">
        <head>
            <meta charset="UTF-8">
            <meta name="viewport" content="width=device-width, initial-scale=1.0">
            <title>Pantry - Pantry to Recipe</title>
        </head>
        <body>
            <h1>Pantry</h1>
            <p>Pantry item management is coming soon.</p>
        </body>
        </html>
    """)
