### INF601 - Advanced Programming in Python
### Rachel White
### Final Project


# Pantry to Recipe

Track what's in your pantry, watch expiration dates, and find recipes that use up what you already have.

## Description

Pantry to Recipe is a Flask web app for reducing food waste. Users register for an account and log in to track pantry, fridge, and freezer items with quantity, unit, category, and expiration date. The app flags items as expired, expiring soon (within 3 days), or fresh, and lets users filter and search their pantry. It searches [TheMealDB](https://www.themealdb.com/api.php) for recipes that use the ingredients already in a user's pantry, ranks them by how well they match (favoring ingredients that are about to expire), and lets users save recipes, mark them cooked, rate them, and leave personal notes. The same pantry/recipe actions are also exposed as a token-authenticated REST API and as tools on a FastMCP server, so an MCP client such as Claude Desktop can manage a user's pantry and recipes directly.

## Getting Started

### Dependencies

* Windows 10/11 (developed and tested on Windows; PowerShell commands below)
* Python 3.11+
* All Python packages are listed in `requirements.txt` (Flask, Flask-SQLAlchemy, Flask-Login, Flask-Migrate, requests, fastmcp, httpx, python-dotenv, pytest, and their dependencies)
* No API key is required — the app uses TheMealDB's public test key by default
* Install with:
```
pip install -r requirements.txt
```

### Installing

* Clone or download this repository to your computer
* No files need to be modified to run the app with default settings
* (Optional) create a `.env` file in the project root to override settings such as `SECRET_KEY`, `DATABASE_URL`, or `THEMEALDB_API_KEY` — none are required for local use
* The SQLite database (`instance/pantry.db`) is created automatically the first time the app runs

### Executing program

* Create and activate a virtual environment, then install dependencies:
```
python -m venv venv
venv\Scripts\activate
pip install -r requirements.txt
```
* Run the app:
```
python run.py
```
* Open a browser to `http://127.0.0.1:5000`
* Register an account, log in, and start adding pantry items
* Run the automated test suite:
```
pytest
```

#### Using the MCP server

* With the app running, log in through the browser, then generate an API token for your account:
```
python test_token.py
```
* Add the token to a `.env` file in the project root:
```
PANTRY_API_URL=http://127.0.0.1:5000
PANTRY_API_TOKEN=<token from the previous step>
```
* Point an MCP client at `mcp_server/server.py`. For Claude Desktop, add this to `claude_desktop_config.json`:
```
{
  "mcpServers": {
    "pantry-to-recipe": {
      "command": "<path to venv>\\Scripts\\python.exe",
      "args": ["<path to project>\\mcp_server\\server.py"]
    }
  }
}
```
* The server exposes `get_pantry_items`, `add_pantry_item`, `get_expiring_items`, `search_recipes`, `get_recipe_details`, `get_saved_recipes`, and `mark_recipe_cooked` as tools, backed by the REST API in `app/api/routes.py`.

## Help

* If `pip install` fails on a package, make sure you're using Python 3.11+ and that your virtual environment is activated.
* If registering/logging in fails with a database error, the tables may be missing. Recreate them with:
```
python -c "from app import create_app; create_app()"
```
* If the MCP server can't reach the API, confirm the Flask app is running and that `PANTRY_API_URL`/`PANTRY_API_TOKEN` in `.env` are correct.
* To see all registered routes for debugging:
```
python -c "from app import create_app; print(create_app().url_map)"
```

## Authors

Rachel White
r_white4@mail.fhsu.edu

## Version History

* 0.1
    * Initial release: accounts, pantry CRUD, expiration tracking, TheMealDB recipe recommendations, saved/rated/cooked recipes, token-authenticated REST API, and MCP server
    * See [commit history](https://github.com/rachelr801/finalprojectRachelWhite/commits/main)

## License

No license has been specified for this project.

## Acknowledgments

* [TheMealDB](https://www.themealdb.com/api.php) — free recipe API used for recipe search and details
* [FastMCP](https://gofastmcp.com) — framework used to build the MCP server
* [awesome-readme](https://github.com/matiassingers/awesome-readme)

## AI Usage

Claude (Claude Code) was used throughout this project as a coding assistant. It helped:

* Diagnose and fix bugs (import/typo errors, mismatches between model fields and the templates/routes using them, a broken API token bootstrap endpoint, an MCP tool timeout, and a serious bug where the test suite was dropping tables in the real database instead of an isolated in-memory one)
* Scaffold and build the token-authenticated REST API (`app/api/routes.py`) and the FastMCP server (`mcp_server/server.py`) that exposes it as tools
* Manually test the app end-to-end in a browser (registration, login, pantry CRUD, recipe recommendations, saved/rated/cooked recipes) and exercise the REST API and MCP tools directly
* Write and format this README

All AI-assisted changes were reviewed, tested, and run by me before being committed.
* [PurpleBooth](https://gist.github.com/PurpleBooth/109311bb0361f32d87a2)
