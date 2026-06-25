# NutriAgent

NutriAgent is a single-user nutrition tracking MVP built as a portfolio
project. It combines AI-assisted meal input, a self-growing local food
knowledge base, deterministic nutrition calculations, and daily/weekly
analytics.

The project focuses on AI, data processing, and nutrition tracking instead of
authentication or multi-user SaaS infrastructure.

## MVP Features

- Log meals using natural language.
- Upload food photos, Nutrition Facts labels, and ingredient lists.
- Track calories, protein, fat, carbohydrates, sodium, and fiber.
- Search the local food database before external nutrition sources.
- Cache retrieved food data in SQLite.
- Show nutrition consumed, daily targets, and remaining amounts.
- Produce daily summaries and weekly analytics.

NutriAgent reports objective nutrition totals. It does not generate meal or
diet recommendations.

## Current Implementation

The first development milestone includes:

- FastAPI application skeleton and health endpoint.
- SQLite database initialization with SQLAlchemy.
- Six MVP tables: `profile`, `foods`, `meal_logs`, `uploads`,
  `daily_summary`, and `weekly_summary`.
- A small repository layer for food, meal log, and daily summary operations.
- A Claude-powered natural-language meal parser with validated JSON output.
- A complete local-food meal logging workflow at `POST /meals/text`.
- Food knowledge-base create, search, read, and update endpoints.

Ordinary food-photo recognition, ingredient-list parsing, external nutrition
APIs, and Streamlit pages are not implemented yet.

## Project Structure

```text
backend/app/
├── api/          # FastAPI route modules
├── database/     # SQLAlchemy models, sessions, and repository functions
├── parsers/      # Future text and image parsers
├── providers/    # Future nutrition data source clients
├── schemas/      # Future request and response schemas
├── services/     # Future application workflows and calculations
└── utils/        # Shared utilities

frontend/         # Future Streamlit application
data/uploads/     # Uploaded images
docs/             # Project documentation
```

## Setup

Create and activate a virtual environment:

```bash
python -m venv .venv
```

On Windows PowerShell:

```powershell
.\.venv\Scripts\Activate.ps1
```

Install dependencies:

```bash
pip install -r requirements.txt
```

Copy `.env.example` to `.env`. The default database setting is:

```env
DATABASE_URL=sqlite:///./data/nutriagent.db
ANTHROPIC_API_KEY=your_api_key
CLAUDE_MODEL=claude-haiku-4-5
```

## Initialize the Database

Run from the project root:

```bash
python -m backend.app.database.init_db
```

This creates `data/nutriagent.db`, all six tables, and the default single-user
profile.

## Run the API

```bash
uvicorn backend.app.main:app --reload
```

Open:

- API health check: <http://127.0.0.1:8000/health>
- Interactive API docs: <http://127.0.0.1:8000/docs>

## Food Management API

Add food nutrition values normalized per 100 grams:

```http
POST /foods
```

```json
{
  "food_name": "米饭",
  "calories_per_100g": 116,
  "protein_per_100g": 2.6,
  "fat_per_100g": 0.3,
  "carbs_per_100g": 25.9,
  "sodium_per_100g": 2,
  "fiber_per_100g": 0.3,
  "source": "manual"
}
```

Available operations:

- `POST /foods` — add a food.
- `GET /foods?query=米饭` — search or list foods.
- `GET /foods/{food_id}` — retrieve one food.
- `PATCH /foods/{food_id}` — update selected fields.

## Claude Text Meal Endpoint

Claude extracts the date, time, meal type, food names, and weights from natural
language. The structured result is validated before database access.

```http
POST /meals/text
Content-Type: application/json
```

```json
{
  "text": "今天午饭吃了番茄炒蛋250g，米饭150g"
}
```

If every food exists in the local `foods` table, NutriAgent writes the meal
logs, refreshes the daily summary, and returns the meal and daily totals.
Otherwise it returns `status: "needs_lookup"` with the missing food names and
does not write a partial meal.

The intended workflow is:

```text
POST /meals/text
→ Claude parses the meal
→ local foods lookup
→ needs_lookup if any food is missing
→ add missing foods with POST /foods
→ submit the meal again
→ meal logs and daily summary are updated
```

The Claude parser never supplies nutrition values. Nutrition always comes from
the local `foods` table and is calculated deterministically.

## Nutrition Facts Label Upload

Upload a supported image as multipart form data:

```http
POST /uploads/nutrition-label
```

Form fields:

- `image` — JPEG, PNG, GIF, or WebP, up to 7 MB.
- `food_name` — required.
- `brand_name` — optional.
- `serving_size` — optional override, such as `40g`.

Claude Vision performs OCR and extracts per-serving calories, protein, fat,
carbohydrates, sodium, and fiber. It does not generate health advice.

When a gram-based serving size is available, NutriAgent returns a
`food_candidate` normalized per 100 grams:

```text
per_100g = per_serving / serving_grams × 100
```

The candidate is not saved automatically. Review it and submit it through
`POST /foods`. If grams cannot be determined, the endpoint returns
`needs_serving_grams` without creating a food record.

Every attempt saves the image under `data/uploads/` and writes an `uploads`
database record containing the file path, original filename, extracted Claude
text, structured parser result, and processing status.

## Planned Data Lookup Order

```text
Local SQLite foods
→ FatSecret
→ USDA FoodData Central
→ Open Food Facts
→ LLM + web search fallback
→ Cache result in SQLite
```

External integrations are intentionally deferred to later milestones.
