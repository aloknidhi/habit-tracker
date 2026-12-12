"""Tests for CLI commands."""

from __future__ import annotations

from pathlib import Path

import pytest
from click.testing import CliRunner
from habit_tracker.cli import main


@pytest.fixture
def runner() -> CliRunner:
    return CliRunner()


@pytest.fixture
def isolated_store(tmp_path: Path) -> Path:
    return tmp_path / "habits.json"


def test_add_habit(runner: CliRunner, isolated_store: Path) -> None:
    args = ["--data-file", str(isolated_store), "add", "Exercise", "-d", "Daily workout"]
    result = runner.invoke(main, args)
    assert result.exit_code == 0
    assert "Added habit: Exercise" in result.output


def test_add_duplicate(runner: CliRunner, isolated_store: Path) -> None:
    runner.invoke(main, ["--data-file", str(isolated_store), "add", "Exercise"])
    result = runner.invoke(main, ["--data-file", str(isolated_store), "add", "Exercise"])
    assert result.exit_code == 1
    assert "already exists" in result.output


def test_remove_habit(runner: CliRunner, isolated_store: Path) -> None:
    runner.invoke(main, ["--data-file", str(isolated_store), "add", "Exercise"])
    result = runner.invoke(main, ["--data-file", str(isolated_store), "remove", "Exercise", "-y"])
    assert result.exit_code == 0
    assert "Removed habit: Exercise" in result.output


def test_done_command(runner: CliRunner, isolated_store: Path) -> None:
    runner.invoke(main, ["--data-file", str(isolated_store), "add", "Read"])
    result = runner.invoke(main, ["--data-file", str(isolated_store), "done", "Read"])
    assert result.exit_code == 0
    assert "✓" in result.output
    assert "streak: 1" in result.output


def test_done_twice(runner: CliRunner, isolated_store: Path) -> None:
    runner.invoke(main, ["--data-file", str(isolated_store), "add", "Read"])
    runner.invoke(main, ["--data-file", str(isolated_store), "done", "Read"])
    result = runner.invoke(main, ["--data-file", str(isolated_store), "done", "Read"])
    assert result.exit_code == 0
    assert "Already completed today" in result.output


def test_undo_command(runner: CliRunner, isolated_store: Path) -> None:
    runner.invoke(main, ["--data-file", str(isolated_store), "add", "Read"])
    runner.invoke(main, ["--data-file", str(isolated_store), "done", "Read"])
    result = runner.invoke(main, ["--data-file", str(isolated_store), "undo", "Read"])
    assert result.exit_code == 0
    assert "✗" in result.output


def test_list_today(runner: CliRunner, isolated_store: Path) -> None:
    runner.invoke(main, ["--data-file", str(isolated_store), "add", "Read"])
    runner.invoke(main, ["--data-file", str(isolated_store), "add", "Exercise"])
    runner.invoke(main, ["--data-file", str(isolated_store), "done", "Read"])
    result = runner.invoke(main, ["--data-file", str(isolated_store), "list"])
    assert result.exit_code == 0
    assert "Read" in result.output
    assert "✓" in result.output


def test_list_all(runner: CliRunner, isolated_store: Path) -> None:
    runner.invoke(main, ["--data-file", str(isolated_store), "add", "Read"])
    runner.invoke(main, ["--data-file", str(isolated_store), "add", "Exercise"])
    result = runner.invoke(main, ["--data-file", str(isolated_store), "list", "--all"])
    assert result.exit_code == 0
    assert "Read" in result.output
    assert "Exercise" in result.output


def test_stats_command(runner: CliRunner, isolated_store: Path) -> None:
    runner.invoke(main, ["--data-file", str(isolated_store), "add", "Read"])
    runner.invoke(main, ["--data-file", str(isolated_store), "done", "Read"])
    result = runner.invoke(main, ["--data-file", str(isolated_store), "stats", "Read"])
    assert result.exit_code == 0
    assert "Read" in result.output


def test_dashboard_empty(runner: CliRunner, isolated_store: Path) -> None:
    result = runner.invoke(main, ["--data-file", str(isolated_store)])
    assert result.exit_code == 0
    assert "No habits yet" in result.output


def test_invalid_habit(runner: CliRunner, isolated_store: Path) -> None:
    result = runner.invoke(main, ["--data-file", str(isolated_store), "done", "Nonexistent"])
    assert result.exit_code == 1
    assert "not found" in result.output
