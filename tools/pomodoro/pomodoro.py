#!/usr/bin/env python3
"""pomodoro: a focused-work timer for your terminal.

Classic 25/5 Pomodoro cycles with a live progress bar, a terminal bell
when each phase ends, and a local session log so ``stats`` can show your
focus history. Pure Python standard library, works offline, no account.
"""
from __future__ import annotations

import argparse
import json
import os
import sys
import time
from datetime import datetime, timedelta
from pathlib import Path

STAR_LINE = "Enjoying it? Give us a star ⭐ https://github.com/zenyi0910/tw-toolbox"
LABELS = {"focus": "🍅 Focus", "break": "☕ Break", "long-break": "🌴 Long break"}


def default_log_path() -> Path:
    env = os.environ.get("POMODORO_LOG")
    return Path(env).expanduser() if env else Path.home() / ".pomodoro" / "sessions.jsonl"


def format_clock(seconds: float) -> str:
    total = max(0, round(seconds))
    return f"{total // 60:02d}:{total % 60:02d}"


def progress_bar(fraction: float, width: int = 30) -> str:
    fraction = max(0.0, min(1.0, fraction))
    filled = round(fraction * width)
    return "█" * filled + "░" * (width - filled)


def phase_schedule(work: float, short_break: float, long_break: float,
                   cycles: int, long_every: int = 4) -> list[dict]:
    """Ordered phases. No break is scheduled after the final focus block."""
    phases = []
    for cycle in range(1, cycles + 1):
        phases.append({"kind": "focus", "minutes": work, "cycle": cycle})
        if cycle < cycles:
            kind = "long-break" if cycle % long_every == 0 else "break"
            minutes = long_break if kind == "long-break" else short_break
            phases.append({"kind": kind, "minutes": minutes, "cycle": cycle})
    return phases


def plan_text(phases: list[dict], task: str | None = None) -> str:
    lines = [f"Plan{f' for: {task}' if task else ''}"]
    total = 0.0
    for phase in phases:
        total += phase["minutes"]
        lines.append(f"  {LABELS[phase['kind']]} #{phase['cycle']}: "
                     f"{format_clock(phase['minutes'] * 60)}")
    lines.append(f"  Total: {format_clock(total * 60)} "
                 f"({sum(p['minutes'] for p in phases if p['kind'] == 'focus'):g} focus min)")
    return "\n".join(lines)


def run_phases(phases, *, task=None, bell=True, tick=1.0,
               sleep_fn=time.sleep, monotonic=time.monotonic,
               emit=print, live=None) -> dict:
    """Run phases; injectable clock/sleep/emit keep this unit-testable.

    ``live(line)`` receives in-place progress updates when given (a TTY);
    otherwise progress lines go through ``emit``.
    """
    completed_focus = 0
    focus_minutes = 0.0
    for phase in phases:
        total_seconds = phase["minutes"] * 60
        label = LABELS[phase["kind"]]
        suffix = f" — {task}" if task and phase["kind"] == "focus" else ""
        emit(f"{label} #{phase['cycle']} ({format_clock(total_seconds)}){suffix}")
        start = monotonic()
        while True:
            elapsed = monotonic() - start
            remaining = total_seconds - elapsed
            if remaining <= 0:
                break
            line = (f"  [{progress_bar(elapsed / total_seconds)}] "
                    f"{format_clock(remaining)} left")
            if live is not None:
                live(line)
            else:
                emit(line)
            sleep_fn(min(tick, remaining))
        done = f"  [{progress_bar(1.0)}] {format_clock(0)} left"
        if live is not None:
            live(done + "\n")
        else:
            emit(done)
        if bell:
            emit("\a", end="")
        emit(f"✅ {label} #{phase['cycle']} done!")
        if phase["kind"] == "focus":
            completed_focus += 1
            focus_minutes += phase["minutes"]
    return {"completed_focus": completed_focus, "focus_minutes": focus_minutes}


def append_log(path: Path, record: dict) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with open(path, "a", encoding="utf-8") as fh:
        fh.write(json.dumps(record, ensure_ascii=False) + "\n")


def load_log(path: Path) -> list[dict]:
    if not path.exists():
        return []
    records = []
    for line in path.read_text(encoding="utf-8").splitlines():
        line = line.strip()
        if line:
            try:
                records.append(json.loads(line))
            except json.JSONDecodeError:
                continue  # tolerate a hand-edited or truncated line
    return records


def summarize(records: list[dict], today=None) -> dict:
    today = today or datetime.now().astimezone().date()
    week_start = today - timedelta(days=6)

    def minutes_since(day) -> float:
        return sum(r.get("focus_minutes", 0) for r in records
                   if r.get("date", "") >= day.isoformat())

    return {
        "sessions": len(records),
        "focus_blocks": sum(r.get("completed_focus", 0) for r in records),
        "total_focus_minutes": sum(r.get("focus_minutes", 0) for r in records),
        "today_focus_minutes": minutes_since(today),
        "last_7_days_focus_minutes": minutes_since(week_start),
    }


def stats_text(summary: dict) -> str:
    return "\n".join([
        "🍅 Pomodoro stats",
        f"  sessions logged:    {summary['sessions']}",
        f"  focus blocks done:  {summary['focus_blocks']}",
        f"  total focus:        {summary['total_focus_minutes']:g} min",
        f"  today:              {summary['today_focus_minutes']:g} min",
        f"  last 7 days:        {summary['last_7_days_focus_minutes']:g} min",
    ])


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="pomodoro", description="A Pomodoro focus timer for your terminal.")
    parser.add_argument("--log", type=Path, default=None,
                        help="session log (default: ~/.pomodoro/sessions.jsonl or $POMODORO_LOG)")
    parser.add_argument("--json", action="store_true", help="print stats as JSON")
    sub = parser.add_subparsers(dest="command")

    start = sub.add_parser("start", help="start a session (default)")
    start.add_argument("--work", type=float, default=25, help="focus minutes (default 25)")
    start.add_argument("--break", dest="short_break", type=float, default=5,
                       help="short break minutes (default 5)")
    start.add_argument("--long-break", type=float, default=15,
                       help="long break minutes (default 15)")
    start.add_argument("--cycles", type=int, default=4, help="focus blocks (default 4)")
    start.add_argument("--long-every", type=int, default=4,
                       help="long break after every N focus blocks (default 4)")
    start.add_argument("--task", default=None, help="what you are focusing on")
    start.add_argument("--no-bell", action="store_true", help="silence the terminal bell")
    start.add_argument("--no-log", action="store_true", help="do not record this session")
    start.add_argument("--tick", type=float, default=1.0,
                       help="progress update interval in seconds (default 1)")

    plan = sub.add_parser("plan", help="show the schedule without running it")
    plan.add_argument("--work", type=float, default=25)
    plan.add_argument("--break", dest="short_break", type=float, default=5)
    plan.add_argument("--long-break", type=float, default=15)
    plan.add_argument("--cycles", type=int, default=4)
    plan.add_argument("--long-every", type=int, default=4)
    plan.add_argument("--task", default=None)

    sub.add_parser("stats", help="show focus history from the local log")
    return parser


def _validate(args) -> str | None:
    for name in ("work", "short_break", "long_break"):
        if getattr(args, name) <= 0:
            return f"--{name.replace('_', '-')} must be greater than 0"
    if args.cycles < 1:
        return "--cycles must be at least 1"
    if args.long_every < 1:
        return "--long-every must be at least 1"
    if getattr(args, "tick", 1.0) <= 0:
        return "--tick must be greater than 0"
    return None


def main(argv: list[str] | None = None) -> int:
    args = build_parser().parse_args(argv)
    command = args.command or "start"
    log_path = args.log or default_log_path()

    if command == "stats":
        summary = summarize(load_log(log_path))
        print(json.dumps(summary, indent=2) if args.json else stats_text(summary))
        print(STAR_LINE)
        return 0

    if command == "start" and not hasattr(args, "work"):
        # Bare `pomodoro` with no subcommand: re-parse with defaults.
        args = build_parser().parse_args(["start"])
        args.log = log_path
    error = _validate(args)
    if error:
        print(error, file=sys.stderr)
        return 2
    phases = phase_schedule(args.work, args.short_break, args.long_break,
                            args.cycles, args.long_every)

    if command == "plan":
        print(plan_text(phases, args.task))
        print(STAR_LINE)
        return 0

    live = None
    if sys.stdout.isatty():
        def live(line):  # noqa: F811 - in-place carriage-return update
            print("\r" + line, end="", flush=True)
    try:
        result = run_phases(phases, task=args.task, bell=not args.no_bell,
                            tick=args.tick, live=live)
    except KeyboardInterrupt:
        print("\n⏹️  Session interrupted. Partial focus was not logged.")
        return 130
    print(f"🎉 Session complete: {result['completed_focus']} focus block(s), "
          f"{result['focus_minutes']:g} focus min"
          f"{f' on: {args.task}' if args.task else ''}.")
    if not args.no_log:
        append_log(log_path, {
            "date": datetime.now().astimezone().date().isoformat(),
            "task": args.task,
            "completed_focus": result["completed_focus"],
            "focus_minutes": result["focus_minutes"],
        })
    print(STAR_LINE)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
