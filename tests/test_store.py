import sys
import pathlib
from datetime import datetime, date, time

ROOT = pathlib.Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from store.store import InMemoryCalendarStore
from python_project.domain.models import Event


def test_store_add_and_get():
    store = InMemoryCalendarStore()
    d = date.today()
    e1 = Event("X", "Meet", datetime.combine(d, time(9, 0)), datetime.combine(d, time(10, 0)))
    e2 = Event("X", "Other", datetime.combine(d, time(11, 0)), datetime.combine(d, time(12, 0)))
    store.add_events([e1, e2])

    assert set(store.get_all_people()) == {"X"}
    assert len(store.get_events("X", on_date=d)) == 2
    assert len(store.get_events("X")) == 2
    assert store.get_events("Nonexistent", on_date=d) == []
