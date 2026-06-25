"""Tests for the Claude text parser without calling the real API."""

from datetime import datetime
from types import SimpleNamespace
from zoneinfo import ZoneInfo

import pytest

from backend.app.parsers.text_parser import MealParserError, parse_meal_text


class FakeMessages:
    def __init__(self, response_text: str) -> None:
        self.response_text = response_text
        self.last_request = None

    def create(self, **kwargs):
        self.last_request = kwargs
        return SimpleNamespace(
            content=[SimpleNamespace(type="text", text=self.response_text)]
        )


class FakeAnthropic:
    def __init__(self, response_text: str) -> None:
        self.messages = FakeMessages(response_text)


def test_claude_parser_validates_structured_meal() -> None:
    client = FakeAnthropic(
        """
        {
          "date": "2026-06-25",
          "time": "12:30",
          "meal_type": "Lunch",
          "items": [
            {"food_name": "番茄炒蛋", "grams": 250},
            {"food_name": "米饭", "grams": 150}
          ]
        }
        """
    )

    parsed = parse_meal_text(
        "今天午饭吃了番茄炒蛋250g，米饭150g",
        now=datetime(2026, 6, 25, 10, 0, tzinfo=ZoneInfo("America/New_York")),
        client=client,
    )

    assert parsed.date.isoformat() == "2026-06-25"
    assert parsed.time.strftime("%H:%M") == "12:30"
    assert [(item.food_name, item.grams) for item in parsed.items] == [
        ("番茄炒蛋", 250.0),
        ("米饭", 150.0),
    ]
    assert "Current local datetime: 2026-06-25T10:00:00-04:00" in (
        client.messages.last_request["messages"][0]["content"]
    )


def test_claude_parser_rejects_invalid_json() -> None:
    with pytest.raises(MealParserError, match="invalid meal structure"):
        parse_meal_text(
            "午饭",
            client=FakeAnthropic("not-json"),
        )
