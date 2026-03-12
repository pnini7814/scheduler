import sys
import pathlib
from datetime import timedelta, time, date

ROOT = pathlib.Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from io_comp.parser import CsvCalendarParser
from store.store import InMemoryCalendarStore
from scheduler.scheduler import AvailabilityScheduler
from output.formatters import StartTimeFormatter


def test_integration_alice_jack_common_slots():
    parser = CsvCalendarParser()
    events = parser.parse(str(ROOT / "resources" / "calendar.csv"))

    store = InMemoryCalendarStore()
    store.add_events(events)

    target_date = date.today()
    sched = AvailabilityScheduler(store, day_start=time(7, 0), day_end=time(19, 0), granularity=timedelta(minutes=30))
    slots = sched.find_available_slots(["Alice", "Jack"], timedelta(minutes=30), on_date=target_date)

    assert any(s.strftime("%H:%M") == "10:00" for s in slots)

    fmt = StartTimeFormatter()
    out = fmt.format(slots)
    assert "10:00" in out
