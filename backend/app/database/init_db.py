"""Command-line database initializer."""

from backend.app.database.connection import init_db


if __name__ == "__main__":
    init_db()
    print("NutriAgent database initialized.")
