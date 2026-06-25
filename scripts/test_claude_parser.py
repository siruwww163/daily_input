"""Run one real Claude text-parser smoke test without database writes."""

import json
import sys

from backend.app.config import ANTHROPIC_API_KEY, CLAUDE_MODEL
from backend.app.parsers.text_parser import MealParserError, parse_meal_text


SAMPLE_INPUT = "今天午饭吃了番茄炒蛋250g，米饭150g"


def main() -> int:
    if not ANTHROPIC_API_KEY:
        print(
            "ANTHROPIC_API_KEY is missing. Copy .env.example to .env and add "
            "your Claude API key.",
            file=sys.stderr,
        )
        return 1

    print(f"Testing Claude model: {CLAUDE_MODEL}")
    print(f"Input: {SAMPLE_INPUT}")

    try:
        parsed = parse_meal_text(SAMPLE_INPUT)
    except MealParserError as exc:
        print(f"Claude parser smoke test failed: {exc}", file=sys.stderr)
        return 1

    payload = parsed.model_dump(mode="json")
    serialized = json.dumps(payload, ensure_ascii=False, indent=2)
    json.loads(serialized)

    print("Claude parser smoke test passed. Valid JSON:")
    print(serialized)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
