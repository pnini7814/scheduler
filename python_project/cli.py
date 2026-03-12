from argparse import ArgumentParser
from datetime import timedelta, date
from typing import Optional

from python_project.services import DataService, CalendarService
from output.formatters import RangeFormatter


def run(argv: Optional[list] = None) -> int:
    p = ArgumentParser(prog="Comp-calendar")
    p.add_argument("--file", default="resources/calendar.csv", help="Path to calendar CSV")
    p.add_argument("--people", required=False, help="Comma-separated people names (default: all people in CSV)")
    p.add_argument("--duration", type=int, required=False, help="Meeting duration in minutes (default: 30)")
    p.add_argument("--date", required=False, help="Optional date YYYY-MM-DD")
    args = p.parse_args(argv)

    ds = DataService()
    ds.load(args.file)

    cs = CalendarService(ds)

    if args.people:
        people = [s.strip() for s in args.people.split(",") if s.strip()]
    else:
        people = ds.get_store().get_all_people()

    duration = timedelta(minutes=(args.duration if args.duration is not None else 30))
    target_date = date.fromisoformat(args.date) if args.date else None

    ranges = cs.find_available_ranges(people, duration, on_date=target_date)

    print(RangeFormatter().format(ranges))
    return 0
