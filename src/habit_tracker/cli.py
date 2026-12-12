"""Command-line interface for habit tracker."""

from __future__ import annotations

import sys
from datetime import date
from pathlib import Path

import click
from rich.console import Console
from rich.panel import Panel
from rich.prompt import Confirm
from rich.table import Table
from rich.text import Text

from habit_tracker.models import Habit, HabitStore

console = Console()

DEFAULT_DATA_DIR = Path.home() / ".local" / "share" / "habit-tracker"
DEFAULT_DATA_FILE = DEFAULT_DATA_DIR / "habits.json"


def get_store(ctx: click.Context) -> HabitStore:
    path = ctx.obj.get("data_file") if ctx.obj else DEFAULT_DATA_FILE
    return HabitStore(path)


@click.group(invoke_without_command=True)
@click.option(
    "--data-file",
    type=click.Path(path_type=Path),
    default=DEFAULT_DATA_FILE,
    help="Path to habit data file",
)
@click.pass_context
def main(ctx: click.Context, data_file: Path) -> None:
    """Habit Tracker - Track habits, build streaks, see progress."""
    ctx.ensure_object(dict)
    ctx.obj["data_file"] = data_file

    if ctx.invoked_subcommand is None:
        show_dashboard(get_store(ctx))


@main.command()
@click.argument("name")
@click.option("-d", "--description", default="", help="Habit description")
@click.pass_context
def add(ctx: click.Context, name: str, description: str) -> None:
    """Add a new habit."""
    store = get_store(ctx)
    if name in store:
        console.print(f"[red]Habit '{name}' already exists[/red]")
        sys.exit(1)

    habit = Habit(name=name, description=description)
    store.add(habit)
    console.print(f"[green]Added habit:[/green] {name}")


@main.command()
@click.argument("name")
@click.option("-y", "--yes", is_flag=True, help="Skip confirmation")
@click.pass_context
def remove(ctx: click.Context, name: str, yes: bool) -> None:
    """Remove a habit."""
    store = get_store(ctx)
    if name not in store:
        console.print(f"[red]Habit '{name}' not found[/red]")
        sys.exit(1)

    if not yes and not Confirm.ask(f"Delete habit '{name}'?"):
        console.print("Cancelled")
        return

    store.remove(name)
    console.print(f"[green]Removed habit:[/green] {name}")


@main.command(name="list")
@click.option("--all", "show_all", is_flag=True, help="Show all habits (default: today only)")
@click.pass_context
def list_habits(ctx: click.Context, show_all: bool) -> None:
    """List habits."""
    store = get_store(ctx)
    habits = store.list_all() if show_all else store.list_today()

    if not habits:
        console.print("[yellow]No habits found[/yellow]")
        return

    table = Table(title="Habits" + (" (All)" if show_all else " (Today)"))
    table.add_column("Name", style="cyan")
    table.add_column("Streak", style="green", justify="right")
    table.add_column("Longest", style="yellow", justify="right")
    table.add_column("Rate (30d)", style="blue", justify="right")
    table.add_column("Today", justify="center")
    table.add_column("Description")

    for habit in sorted(habits, key=lambda h: (-h.current_streak(), h.name)):
        today_done = "✓" if habit.is_completed_today() else "✗"
        table.add_row(
            habit.name,
            str(habit.current_streak()),
            str(habit.longest_streak()),
            f"{habit.completion_rate():.0f}%",
            today_done,
            habit.description or "—",
        )

    console.print(table)


@main.command()
@click.argument("name")
@click.pass_context
def done(ctx: click.Context, name: str) -> None:
    """Mark habit as done for today."""
    store = get_store(ctx)
    habit = store.get(name)
    if not habit:
        console.print(f"[red]Habit '{name}' not found[/red]")
        sys.exit(1)

    if habit.is_completed_today():
        console.print("[yellow]Already completed today[/yellow]")
        return

    habit.mark_today()
    store.save()
    console.print(f"[green]✓[/green] {name} — streak: {habit.current_streak()}")


@main.command()
@click.argument("name")
@click.pass_context
def undo(ctx: click.Context, name: str) -> None:
    """Remove today's completion."""
    store = get_store(ctx)
    habit = store.get(name)
    if not habit:
        console.print(f"[red]Habit '{name}' not found[/red]")
        sys.exit(1)

    if habit.unmark_today():
        store.save()
        console.print(f"[green]✗[/green] {name} — streak: {habit.current_streak()}")
    else:
        console.print("[yellow]Not completed today[/yellow]")


@main.command()
@click.argument("name")
@click.pass_context
def stats(ctx: click.Context, name: str) -> None:
    """Show detailed stats for a habit."""
    store = get_store(ctx)
    habit = store.get(name)
    if not habit:
        console.print(f"[red]Habit '{name}' not found[/red]")
        sys.exit(1)

    show_habit_detail(habit)


@main.command()
@click.pass_context
def dashboard(ctx: click.Context) -> None:
    """Show overview dashboard."""
    store = get_store(ctx)
    show_dashboard(store)


def show_dashboard(store: HabitStore) -> None:
    habits = store.list_all()

    if not habits:
        msg = "[yellow]No habits yet. Add one with:[/yellow]\n  habit-tracker add <name>"
        console.print(Panel(msg, title="Habit Tracker"))
        return

    # Summary stats
    total = len(habits)
    done_today = len(store.list_today())
    avg_streak = sum(h.current_streak() for h in habits) / total if total else 0

    summary = Table.grid(padding=1)
    summary.add_column(style="bold")
    summary.add_column()
    summary.add_row("Total habits:", str(total))
    summary.add_row("Done today:", f"{done_today}/{total}")
    summary.add_row("Avg streak:", f"{avg_streak:.1f}")

    console.print(Panel(summary, title="[bold]Dashboard[/bold]", border_style="blue"))

    # Today's habits
    today_habits = store.list_today()
    pending = [h for h in habits if not h.is_completed_today()]

    if today_habits:
        table = Table(title="Completed Today", show_header=True)
        table.add_column("Habit", style="cyan")
        table.add_column("Streak", style="green", justify="right")
        for h in sorted(today_habits, key=lambda x: -x.current_streak()):
            table.add_row(h.name, str(h.current_streak()))
        console.print(table)

    if pending:
        table = Table(title="Pending Today", show_header=True)
        table.add_column("Habit", style="cyan")
        table.add_column("Streak", style="yellow", justify="right")
        for h in sorted(pending, key=lambda x: -x.current_streak()):
            table.add_row(h.name, str(h.current_streak()))
        console.print(table)


def show_habit_detail(habit: Habit) -> None:
    # Calendar view (last 4 weeks)
    import plotext as plt  # type: ignore[import-untyped]

    today = date.today()
    weeks = 4
    days_back = weeks * 7

    fig = plt.figure
    fig.clear()
    fig.plot_size(80, 15)
    fig.title(f"Completion Calendar — {habit.name}")

    # Build calendar data
    dates = []
    values = []
    for i in range(days_back):
        if today.day > i:
            d = today.replace(day=today.day - i)
        else:
            d = today.replace(month=today.month - 1, day=today.day + 28 - i)
        dates.append(d.strftime("%m/%d"))
        values.append(1 if d in habit.completions else 0)

    dates.reverse()
    values.reverse()
    fig.bar(dates, values, marker="█")
    fig.label("Date", axis="x")
    fig.label("Done", axis="y")
    fig.show()

    # Stats panel
    stats_text = Text()
    stats_text.append(f"Created: {habit.created_at.isoformat()}\n", style="dim")
    stats_text.append("Current streak: ", style="bold")
    stats_text.append(f"{habit.current_streak()} days\n", style="green")
    stats_text.append("Longest streak: ", style="bold")
    stats_text.append(f"{habit.longest_streak()} days\n", style="yellow")
    stats_text.append("30-day rate: ", style="bold")
    stats_text.append(f"{habit.completion_rate():.1f}%\n", style="blue")
    stats_text.append("Total completions: ", style="bold")
    stats_text.append(f"{len(habit.completions)}", style="cyan")

    console.print(Panel(stats_text, title=f"[bold]{habit.name}[/bold]", border_style="green"))

    if habit.description:
        console.print(Panel(habit.description, title="Description", border_style="dim"))
