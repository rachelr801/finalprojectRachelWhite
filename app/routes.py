# INF601 - Advanced Programming in Python
# Rachel White
# Final Project

from flask import Blueprint, render_template

main = Blueprint("main", __name__)

@main.route("/")
def index():
    return render_template("index.html")