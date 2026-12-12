# Habit Tracker

A beautiful terminal habit tracker with streaks, stats, and visualizations.

![Python](https://img.shields.io/badge/python-3.10+-blue.svg)
![License](https://img.shields.io/badge/license-MIT-green.svg)
![Ruff](https://img.shields.io/endpoint?url=https://raw.githubusercontent.com/astral-sh/ruff/main/assets/badge/v2.json)

## Features

- **Streaks** — Current and longest streak tracking
- **Visual calendar** — 4-week completion heatmap in terminal
- **Stats** — 30-day completion rate, total completions
- **Dashboard** — Quick overview of today's progress
- **JSON storage** — Simple, portable data file
- **Zero config** — Works out of the box

## Install

```bash
# Clone and install in development mode
git clone https://github.com/aloknidhi/habit-tracker
cd habit-tracker
pip install -e ".[dev]"
```

Or install directly with pipx:

```bash
pipx install git+https://github.com/aloknidhi/habit-tracker
```

## Usage

```bash
# Add habits
habit-tracker add exercise -d "Daily workout"
habit-tracker add reading -d "Read 20 pages"
habit-tracker add meditation

# Mark done for today
habit-tracker done exercise

# Undo today's completion
habit-tracker undo exercise

# View dashboard (default command)
habit-tracker

# List today's habits
habit-tracker list

# List all habits with stats
habit-tracker list --all

# Detailed stats with calendar
habit-tracker stats exercise

# Remove a habit
habit-tracker remove meditation -y
```

## Screenshots

### Dashboard
```
┏━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━┓
┃         Dashboard            ┃
┠──────────────────────────────┨
┃ Total habits:     3          ┃
┃ Done today:       2/3        ┃
┃ Avg streak:       5.3        ┃
┗━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━┛

┏━━━━━━━━━━━━━━━━━━━━━━━━━━┳━━━━━━━┓
┃ Completed Today         ┃ Streak ┃
┡━━━━━━━━━━━━━━━━━━━━━━━━━━╇━━━━━━━┩
│ exercise                │     12 │
│ reading                 │      7 │
└─────────────────────────┴────────┘
```

### Stats with Calendar
```
┏━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━┓
┃              exercise                     ┃
┠────────────────────────────────────────────┨
┃ Created: 2024-01-15                       ┃
┃ Current streak: 12 days                   ┃
┃ Longest streak: 12 days                   ┃
┃ 30-day rate: 85.0%                        ┃
┃ Total completions: 42                     ┃
┗━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━┛

Completion Calendar — exercise
  █  █  █  █  █  █  █  █  █  █  █  █  █  █
  █  █  █  █  █  █  █  █  █  █  █  █  █  █
  █  █  █  █  █  █  █  █  █  █  █  █  █  █
  █  █  █  █  █  █  █  █  █  █  █  █  █  █
```

## Development

```bash
# Install dev dependencies
pip install -e ".[dev]"

# Run tests with coverage
pytest

# Format code
ruff format .

# Lint
ruff check .

# Type check
mypy src/habit_tracker

# Pre-commit hooks
pre-commit install
pre-commit run --all-files
```

## Project Structure

```
habit-tracker/
├── src/habit_tracker/
│   ├── __init__.py
│   ├── models.py      # Habit & HabitStore
│   └── cli.py         # Click commands
├── tests/
│   ├── test_models.py
│   └── test_cli.py
├── pyproject.toml
├── README.md
├── LICENSE
├── .gitignore
└── .pre-commit-config.yaml
```

## Data Location

Habits are stored in `~/.local/share/habit-tracker/habits.json` by default.
Override with `--data-file` or `HABIT_TRACKER_DATA` env var.

## License

MIT — see [LICENSE](LICENSE)
