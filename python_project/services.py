from datetime import timedelta
from typing import Optional, List

from io_comp.parser import CsvCalendarParser
from store.store import InMemoryCalendarStore
from scheduler.scheduler import AvailabilityScheduler
from python_project.domain.models import TimeRange


class DataService:
    """Loads calendar data and exposes an in-memory store."""

    def __init__(self, csv_path: str = "resources/calendar.csv"):
        self._csv_path = csv_path
        self._parser = CsvCalendarParser()
        self._store = InMemoryCalendarStore()
        self._loaded = False

    def load(self, path: Optional[str] = None) -> None:
        p = path or self._csv_path
        events = self._parser.parse(p)
        self._store.add_events(events)
        self._loaded = True

    def get_store(self) -> InMemoryCalendarStore:
        if not self._loaded:
            self.load()
        return self._store


class CalendarService:
    """High-level calendar operations using the DataService and scheduler."""

    def __init__(self, data_service: DataService):
        self._data_service = data_service
        self._scheduler = AvailabilityScheduler(self._data_service.get_store())

    def find_available_slots(self, people: List[str], duration: timedelta, on_date=None):
        return self._scheduler.find_available_slots(people, duration, on_date=on_date)

    def find_available_ranges(self, people: List[str], duration: timedelta, on_date=None) -> List[TimeRange]:
        return self._scheduler.find_available_ranges(people, duration, on_date=on_date)
