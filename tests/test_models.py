"""Tests for habit tracker models."""

from __future__ import annotations

from datetime import date, timedelta

import pytest
from habit_tracker.models import Habit, HabitStore


class TestHabit:
    def test_create_habit(self) -> None:
        habit = Habit(name="Exercise")
        assert habit.name == "Exercise"
        assert habit.created_at == date.today()
        assert habit.completions == set()

    def test_mark_today(self) -> None:
        habit = Habit(name="Read")
        assert not habit.is_completed_today()
        habit.mark_today()
        assert habit.is_completed_today()
        assert date.today() in habit.completions

    def test_unmark_today(self) -> None:
        habit = Habit(name="Meditate")
        habit.mark_today()
        assert habit.unmark_today() is True
        assert not habit.is_completed_today()
        assert habit.unmark_today() is False

    def test_current_streak_empty(self) -> None:
        habit = Habit(name="Empty")
        assert habit.current_streak() == 0

    def test_current_streak_today_only(self) -> None:
        habit = Habit(name="Today")
        habit.mark_today()
        assert habit.current_streak() == 1

    def test_current_streak_consecutive(self) -> None:
        habit = Habit(name="Streak")
        today = date.today()
        habit.completions = {today, today - timedelta(days=1), today - timedelta(days=2)}
        assert habit.current_streak() == 3

    def test_current_streak_broken(self) -> None:
        habit = Habit(name="Broken")
        today = date.today()
        habit.completions = {today, today - timedelta(days=2)}
        assert habit.current_streak() == 1

    def test_longest_streak(self) -> None:
        habit = Habit(name="Longest")
        today = date.today()
        habit.completions = {
            today - timedelta(days=10),
            today - timedelta(days=9),
            today - timedelta(days=8),
            today - timedelta(days=5),
            today - timedelta(days=4),
        }
        assert habit.longest_streak() == 3

    def test_completion_rate(self) -> None:
        habit = Habit(name="Rate")
        today = date.today()
        habit.completions = {today - timedelta(days=i) for i in range(15)}
        assert habit.completion_rate(30) == 50.0

    def test_to_dict_roundtrip(self) -> None:
        habit = Habit(name="Roundtrip", description="Test", frequency="weekly")
        habit.mark_today()
        data = habit.to_dict()
        restored = Habit.from_dict(data)
        assert restored.name == habit.name
        assert restored.description == habit.description
        assert restored.frequency == habit.frequency
        assert restored.completions == habit.completions


class TestHabitStore:
    def test_add_and_get(self, tmp_path) -> None:
        store = HabitStore(tmp_path / "habits.json")
        habit = Habit(name="Test")
        store.add(habit)
        assert store.get("Test") == habit
        assert len(store) == 1

    def test_add_duplicate_raises(self, tmp_path) -> None:
        store = HabitStore(tmp_path / "habits.json")
        store.add(Habit(name="Test"))
        with pytest.raises(ValueError):
            store.add(Habit(name="Test"))

    def test_remove(self, tmp_path) -> None:
        store = HabitStore(tmp_path / "habits.json")
        store.add(Habit(name="Test"))
        assert store.remove("Test") is True
        assert "Test" not in store
        assert store.remove("Missing") is False

    def test_list_all(self, tmp_path) -> None:
        store = HabitStore(tmp_path / "habits.json")
        store.add(Habit(name="A"))
        store.add(Habit(name="B"))
        names = {h.name for h in store.list_all()}
        assert names == {"A", "B"}

    def test_list_today(self, tmp_path) -> None:
        store = HabitStore(tmp_path / "habits.json")
        h1 = Habit(name="Done")
        h1.mark_today()
        h2 = Habit(name="NotDone")
        store.add(h1)
        store.add(h2)
        today_names = {h.name for h in store.list_today()}
        assert today_names == {"Done"}

    def test_persistence(self, tmp_path) -> None:
        path = tmp_path / "habits.json"
        store1 = HabitStore(path)
        store1.add(Habit(name="Persist"))
        store1.get("Persist").mark_today()
        store1.save()

        store2 = HabitStore(path)
        habit = store2.get("Persist")
        assert habit is not None
        assert habit.is_completed_today()
