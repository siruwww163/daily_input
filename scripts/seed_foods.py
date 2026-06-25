"""Seed the local food knowledge base with common foods.

Nutrition values are practical MVP defaults per 100 grams. They are intended
for local development and demonstrations, not as medical reference data.
"""

from backend.app.database.connection import SessionLocal, init_db
from backend.app.database.repository import (
    add_food,
    get_food_by_name,
    update_food,
)


SEED_FOODS = [
    {
        "food_name": "米饭",
        "calories_per_100g": 116,
        "protein_per_100g": 2.6,
        "fat_per_100g": 0.3,
        "carbs_per_100g": 25.9,
        "sodium_per_100g": 2,
        "fiber_per_100g": 0.3,
    },
    {
        "food_name": "番茄炒蛋",
        "calories_per_100g": 98,
        "protein_per_100g": 4.8,
        "fat_per_100g": 6.8,
        "carbs_per_100g": 4.5,
        "sodium_per_100g": 220,
        "fiber_per_100g": 0.8,
    },
    {
        "food_name": "炒青菜",
        "calories_per_100g": 65,
        "protein_per_100g": 2.0,
        "fat_per_100g": 4.2,
        "carbs_per_100g": 5.5,
        "sodium_per_100g": 180,
        "fiber_per_100g": 2.2,
    },
    {
        "food_name": "鸡蛋",
        "calories_per_100g": 143,
        "protein_per_100g": 12.6,
        "fat_per_100g": 9.5,
        "carbs_per_100g": 0.7,
        "sodium_per_100g": 142,
        "fiber_per_100g": 0,
    },
    {
        "food_name": "牛奶",
        "calories_per_100g": 61,
        "protein_per_100g": 3.2,
        "fat_per_100g": 3.3,
        "carbs_per_100g": 4.8,
        "sodium_per_100g": 43,
        "fiber_per_100g": 0,
    },
    {
        "food_name": "鸡胸肉",
        "calories_per_100g": 165,
        "protein_per_100g": 31.0,
        "fat_per_100g": 3.6,
        "carbs_per_100g": 0,
        "sodium_per_100g": 74,
        "fiber_per_100g": 0,
    },
    {
        "food_name": "虾",
        "calories_per_100g": 99,
        "protein_per_100g": 24.0,
        "fat_per_100g": 0.3,
        "carbs_per_100g": 0.2,
        "sodium_per_100g": 111,
        "fiber_per_100g": 0,
    },
    {
        "food_name": "牛油果",
        "calories_per_100g": 160,
        "protein_per_100g": 2.0,
        "fat_per_100g": 14.7,
        "carbs_per_100g": 8.5,
        "sodium_per_100g": 7,
        "fiber_per_100g": 6.7,
    },
]


def main() -> None:
    init_db()
    created = 0
    updated = 0

    with SessionLocal() as db:
        for seed in SEED_FOODS:
            food_data = {
                **seed,
                "source": "seed",
                "source_reference": "scripts/seed_foods.py",
                "confidence": 0.7,
            }
            existing = get_food_by_name(db, seed["food_name"])
            if existing is None:
                add_food(db, **food_data)
                created += 1
                action = "created"
            else:
                update_food(db, existing, **food_data)
                updated += 1
                action = "updated"
            print(f"{action}: {seed['food_name']}")

    print(f"Seed complete: {created} created, {updated} updated.")


if __name__ == "__main__":
    main()
