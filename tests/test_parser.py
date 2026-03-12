import sys
import pathlib

ROOT = pathlib.Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from io_comp.parser import CsvCalendarParser


def test_parse_calendar():
    parser = CsvCalendarParser()
    events = parser.parse(str(ROOT / "resources" / "calendar.csv"))
    assert len(events) >= 1
    first = events[0]
    assert first.person == "Alice"
    assert first.subject.lower().startswith("morning")
    assert first.start.time().strftime("%H:%M") == "08:00"
    assert first.end.time().strftime("%H:%M") == "09:30"
