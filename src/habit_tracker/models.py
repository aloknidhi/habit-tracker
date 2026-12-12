"""Data models for habit tracking."""

from __future__ import annotations

import json
from dataclasses import dataclass, field
from datetime import date, timedelta
from pathlib import Path
from typing import Any

from typing_extensions import Self


@dataclass(slots=True)
class Habit:
    """A single habit with completion history."""

    name: str
    created_at: date = field(default_factory=date.today)
    completions: set[date] = field(default_factory=set)
    description: str = ""
    frequency: str = "daily"  # daily, weekly, custom

    def __post_init__(self) -> None:
        if isinstance(self.created_at, str):
            self.created_at = date.fromisoformat(self.created_at)
        self.completions = {
            date.fromisoformat(d) if isinstance(d, str) else d for d in self.completions
        }

    def is_completed_today(self) -> bool:
        return date.today() in self.completions

    def mark_today(self) -> None:
        self.completions.add(date.today())

    def unmark_today(self) -> bool:
        """Remove today's completion. Returns True if was completed."""
        today = date.today()
        if today in self.completions:
            self.completions.remove(today)
            return True
        return False

    def current_streak(self) -> int:
        """Calculate current streak (consecutive days up to today)."""
        if not self.completions:
            return 0

        today = date.today()
        streak = 0
        current = today

        # If today not completed, check from yesterday
        if today not in self.completions:
            if today.day > 1:
                current = today.replace(day=today.day - 1)
            else:
                current = today.replace(month=today.month - 1, day=28)

        while current in self.completions:
            streak += 1
            if current.day > 1:
                current = current.replace(day=current.day - 1)
            else:
                current = current.replace(month=current.month - 1, day=28)

        return streak

    def longest_streak(self) -> int:
        """Calculate longest streak ever."""
        if not self.completions:
            return 0

        sorted_dates = sorted(self.completions)
        max_streak = 1
        current_streak = 1

        for i in range(1, len(sorted_dates)):
            if (sorted_dates[i] - sorted_dates[i - 1]).days == 1:
                current_streak += 1
                max_streak = max(max_streak, current_streak)
            else:
                current_streak = 1

        return max_streak

    def completion_rate(self, days: int = 30) -> float:
        """Completion rate over last N days."""
        if days <= 0:
            return 0.0

        today = date.today()
        start = today - timedelta(days=days - 1)
        total_days = days
        completed = sum(1 for d in self.completions if start <= d <= today)
        return (completed / total_days) * 100 if total_days > 0 else 0.0

    def to_dict(self) -> dict[str, Any]:
        return {
            "name": self.name,
            "created_at": self.created_at.isoformat(),
            "completions": [d.isoformat() for d in sorted(self.completions)],
            "description": self.description,
            "frequency": self.frequency,
        }

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> Self:
        return cls(
            name=data["name"],
            created_at=date.fromisoformat(data["created_at"]),
            completions={date.fromisoformat(d) for d in data.get("completions", [])},
            description=data.get("description", ""),
            frequency=data.get("frequency", "daily"),
        )


class HabitStore:
    """Persist habits to a JSON file."""

    def __init__(self, path: Path | str) -> None:
        self.path = Path(path)
        self._habits: dict[str, Habit] = {}
        self.load()

    def load(self) -> None:
        if not self.path.exists():
            self._habits = {}
            return

        try:
            with self.path.open("r", encoding="utf-8") as f:
                data = json.load(f)
            self._habits = {name: Habit.from_dict(h) for name, h in data.items()}
        except (json.JSONDecodeError, KeyError):
            self._habits = {}

    def save(self) -> None:
        self.path.parent.mkdir(parents=True, exist_ok=True)
        data = {name: habit.to_dict() for name, habit in self._habits.items()}
        with self.path.open("w", encoding="utf-8") as f:
            json.dump(data, f, indent=2, ensure_ascii=False)

    def add(self, habit: Habit) -> None:
        if habit.name in self._habits:
            raise ValueError(f"Habit '{habit.name}' already exists")
        self._habits[habit.name] = habit
        self.save()

    def remove(self, name: str) -> bool:
        if name in self._habits:
            del self._habits[name]
            self.save()
            return True
        return False

    def get(self, name: str) -> Habit | None:
        return self._habits.get(name)

    def list_all(self) -> list[Habit]:
        return list(self._habits.values())

    def list_today(self) -> list[Habit]:
        today = date.today()
        return [h for h in self._habits.values() if today in h.completions]

    def __contains__(self, name: str) -> bool:
        return name in self._habits

    def __len__(self) -> int:
        return len(self._habits)
