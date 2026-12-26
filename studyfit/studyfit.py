"""Fit study tasks into the free hours you have before each deadline."""
import argparse
import json
import os
import re
import sys
from datetime import date, timedelta
from pathlib import Path

DAYS = ["mon", "tue", "wed", "thu", "fri", "sat", "sun"]
GROUPS = {"weekdays": DAYS[:5], "weekends": DAYS[5:], "daily": DAYS}


class StudyfitError(Exception):
    """A problem to show the user without a traceback."""


# --- parsing and formatting ---

def parse_duration(text):
    """'2h', '90m', '1h30m' or '1.5h' -> whole minutes."""
    match = re.fullmatch(r"(?:(\d+(?:\.\d+)?)h)?(?:(\d+)m)?", text.strip().lower())
    if not match or not any(match.groups()):
        raise argparse.ArgumentTypeError(
            f"'{text}' is not a duration (try 2h, 90m or 1h30m)")
    return round(float(match[1] or 0) * 60) + int(match[2] or 0)


def parse_positive_duration(text):
    minutes = parse_duration(text)
    if minutes == 0:
        raise argparse.ArgumentTypeError("duration must be more than zero")
    return minutes


def parse_days(text):
    """'weekdays', 'weekends', 'daily', or a list such as 'mon,wed'."""
    days = []
    for part in text.lower().split(","):
        part = part.strip()
        if part in GROUPS:
            days += GROUPS[part]
        elif part in DAYS:
            days.append(part)
        else:
            raise argparse.ArgumentTypeError(
                f"'{part}' is not a day (try weekdays, weekends, daily or mon,wed)")
    return days


def parse_date(text):
    try:
        return date.fromisoformat(text)
    except ValueError:
        raise argparse.ArgumentTypeError(
            f"'{text}' is not a date (use YYYY-MM-DD)") from None


def fmt_duration(minutes):
    hours, mins = divmod(minutes, 60)
    return (f"{hours}h" if hours else "") + (f"{mins}m" if mins or not hours else "")


def fmt_date(day):
    return day.strftime("%a %d %b %Y")


# --- storage ---

def data_path():
    return Path(os.environ.get("STUDYFIT_FILE") or Path.home() / ".studyfit.json")


def load():
    path = data_path()
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
        return {"free": dict(data["free"]), "tasks": list(data["tasks"])}
    except FileNotFoundError:
        return {"free": {}, "tasks": []}
    except (ValueError, KeyError, TypeError):
        raise StudyfitError(f"{path} is damaged; fix it or move it away") from None


def save(data):
    # Write beside the real file, then swap, so a crash cannot truncate it.
    path = data_path()
    temp = path.with_name(path.name + ".tmp")
    temp.write_text(json.dumps(data, indent=2, ensure_ascii=False) + "\n",
                    encoding="utf-8")
    os.replace(temp, path)


def find_task(data, name):
    for task in data["tasks"]:
        if task["name"].lower() == name.lower():
            return task
    return None


# --- planning ---

def make_plan(free, tasks, today):
    """Give the free time to the earliest deadline first.

    Work must finish before the due date, so the due date itself is not used.
    Returns ([(day, name, minutes)], {name: minutes that did not fit}).
    """
    sessions, short, used = [], {}, {}
    for task in sorted(tasks, key=lambda t: t["due"]):
        left = task["needs"]
        due = date.fromisoformat(task["due"])
        day = today
        while left and day < due:
            room = free.get(DAYS[day.weekday()], 0) - used.get(day, 0)
            minutes = min(room, left)
            if minutes > 0:
                sessions.append((day, task["name"], minutes))
                used[day] = used.get(day, 0) + minutes
                left -= minutes
            day += timedelta(days=1)
        if left:
            short[task["name"]] = left
    sessions.sort(key=lambda s: s[0])
    return sessions, short


# --- commands ---

def cmd_free(args):
    data = load()
    for day in args.days:
        data["free"][day] = args.duration
    save(data)
    print("Free time: " + ", ".join(
        f"{d} {fmt_duration(data['free'][d])}" for d in DAYS if data["free"].get(d)))


def cmd_add(args):
    data = load()
    if find_task(data, args.name):
        raise StudyfitError(f"'{args.name}' already exists")
    if args.due <= date.today():
        raise StudyfitError("the due date must be after today")
    data["tasks"].append(
        {"name": args.name, "due": args.due.isoformat(), "needs": args.needs})
    save(data)
    print(f"Added {args.name}: {fmt_duration(args.needs)}, due {fmt_date(args.due)}")


def cmd_list(args):
    tasks = load()["tasks"]
    if not tasks:
        print("No tasks.")
    for task in sorted(tasks, key=lambda t: t["due"]):
        due = fmt_date(date.fromisoformat(task["due"]))
        print(f"{due}  {fmt_duration(task['needs']):>6} left  {task['name']}")


def cmd_done(args):
    data = load()
    task = find_task(data, args.name)
    if not task:
        raise StudyfitError(f"no task called '{args.name}' (see: studyfit list)")
    if args.spent and args.spent < task["needs"]:
        task["needs"] -= args.spent
        print(f"{task['name']}: {fmt_duration(task['needs'])} left")
    else:
        data["tasks"].remove(task)
        print(f"Finished {task['name']}")
    save(data)


def cmd_plan(args):
    data = load()
    if not data["tasks"]:
        print('Nothing to plan. Add a task: '
              'studyfit add "Essay" --due YYYY-MM-DD --needs 3h')
        return 0
    if not any(data["free"].values()):
        raise StudyfitError("no free time set (try: studyfit free weekdays 2h)")
    sessions, short = make_plan(data["free"], data["tasks"], date.today())
    for day, name, minutes in sessions:
        print(f"{fmt_date(day)}  {fmt_duration(minutes):>6}  {name}")
    if sessions:
        print()
    for name, minutes in short.items():
        print(f"Does not fit: {name} is {fmt_duration(minutes)} short")
    if not short:
        print("Everything fits.")
    return 1 if short else 0


def build_parser():
    parser = argparse.ArgumentParser(prog="studyfit", description=__doc__)
    commands = parser.add_subparsers(dest="command", required=True)

    p = commands.add_parser("free", help="set your free time on given days")
    p.add_argument("days", type=parse_days, help="weekdays, weekends, daily or mon,wed")
    p.add_argument("duration", type=parse_duration, help="2h, 90m, 1h30m; 0h clears")
    p.set_defaults(run=cmd_free)

    p = commands.add_parser("add", help="add a task")
    p.add_argument("name")
    p.add_argument("--due", type=parse_date, required=True, help="YYYY-MM-DD")
    p.add_argument("--needs", type=parse_positive_duration, required=True,
                   help="time needed, such as 5h")
    p.set_defaults(run=cmd_add)

    p = commands.add_parser("list", help="show tasks and the time left on each")
    p.set_defaults(run=cmd_list)

    p = commands.add_parser("done", help="finish a task, or log time spent on it")
    p.add_argument("name")
    p.add_argument("--spent", type=parse_positive_duration,
                   help="log this much instead of finishing")
    p.set_defaults(run=cmd_done)

    p = commands.add_parser("plan", help="show what to study on which day")
    p.set_defaults(run=cmd_plan)
    return parser


def main(argv=None):
    args = build_parser().parse_args(argv)
    try:
        return args.run(args) or 0
    except (StudyfitError, OSError) as error:
        print(f"studyfit: {error}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    sys.exit(main())
