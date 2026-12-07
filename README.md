# Pantry to Recipe

INF601 - Advanced Programming in Python — Final Project
Rachel White

A Flask web app for tracking pantry and fridge items, watching expiration
dates, and finding recipes (via [TheMealDB](https://www.themealdb.com/api.php))
that use up the ingredients you already have before they expire.

## Features

- **Accounts** — register, log in, and log out (Flask-Login, hashed passwords).
- **Pantry tracking** — add, edit, and delete pantry/fridge/freezer items with
  quantity, unit, category, and expiration date.
- **Expiration awareness** — items are grouped as expired, expiring soon
  (within 3 days), or fresh, with filtering and search on the pantry page.
- **Recipe recommendations** — searches TheMealDB for recipes matching your
  pantry ingredients and ranks them by how many (and how soon-expiring)
  ingredients they use.
- **Saved recipes** — save a recipe, mark it cooked, rate it, and leave notes.
- **REST API + MCP server** — a token-authenticated JSON API exposes the same
  pantry/recipe actions as tools for an MCP client (e.g. Claude Desktop). See
  [MCP Server](#mcp-server) below.

## Tech Stack

- **Backend:** Flask, Flask-SQLAlchemy, Flask-Login, Flask-Migrate
- **Database:** SQLite
- **External API:** TheMealDB
- **Agentic layer:** [FastMCP](https://gofastmcp.com) + httpx
- **Testing:** pytest

## Project Structure

```
app/
  __init__.py       # application factory
  extensions.py     # db, login_manager, migrate
  models.py         # User, PantryItem, Recipe, SavedRecipe
  routes.py         # "main" blueprint (home page)
  auth.py           # "auth" blueprint (register/login/logout)
  pantry.py         # "pantry" blueprint (pantry CRUD, recommendations, saved recipes)
  api/routes.py     # "api" blueprint (token-authenticated JSON API, /api/v1/*)
  meal_api.py        # TheMealDB HTTP client
  recipe_service.py  # searches + caches recipes for a user's pantry
  recommendations.py # scores cached recipes against pantry items
  templates/          # Jinja templates
  static/css/         # stylesheet
mcp_server/
  server.py          # FastMCP server exposing the API as tools
migrations/          # Flask-Migrate/Alembic migrations
tests/               # pytest suite
config.py            # app configuration
run.py               # dev server entry point
```

## Setup

1. Create and activate a virtual environment:

   ```powershell
   python -m venv venv
   venv\Scripts\activate
   ```

2. Install dependencies:

   ```powershell
   pip install -r requirements.txt
   ```

3. (Optional) Create a `.env` file in the project root for configuration
   overrides. None are required to run the app locally — `config.py` falls
   back to sane defaults (a local SQLite file and TheMealDB's public test
   key). You only need a `.env` file for the MCP server; see
   [MCP Server](#mcp-server).

4. Run the app:

   ```powershell
   python run.py
   ```

   This creates `instance/pantry.db` automatically on first run and serves
   the app at `http://127.0.0.1:5000`.

   Database migrations (for schema changes going forward) are managed with
   Flask-Migrate:

   ```powershell
   flask db upgrade
   ```

## Running Tests

```powershell
pytest
```

This runs the suite in `tests/` (unit tests for recommendations, account
isolation between users, and the full Flask app's routes).

## MCP Server

The `mcp_server/server.py` FastMCP server exposes pantry/recipe actions as
tools (`get_pantry_items`, `add_pantry_item`, `get_expiring_items`,
`search_recipes`, `get_recipe_details`, `get_saved_recipes`,
`mark_recipe_cooked`) backed by the token-authenticated REST API at
`/api/v1/*` in `app/api/routes.py`.

**1. Get an API token.** With the Flask app running, register/log in through
the browser, then generate a token for your account:

```powershell
python test_token.py
```

This logs in (via the session) and prints a token from `POST /api/v1/token`.

**2. Configure the MCP server.** Create a `.env` file in the project root:

```
PANTRY_API_URL=http://127.0.0.1:5000
PANTRY_API_TOKEN=<token from step 1>
```

**3. Point an MCP client at it.** For Claude Desktop, add to
`claude_desktop_config.json`:

```json
{
  "mcpServers": {
    "pantry-to-recipe": {
      "command": "<path to venv>\\Scripts\\python.exe",
      "args": ["<path to project>\\mcp_server\\server.py"]
    }
  }
}
```

The server reads `PANTRY_API_URL` and `PANTRY_API_TOKEN` from the `.env` file
at startup.
