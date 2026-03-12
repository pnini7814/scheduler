from __future__ import annotations
from typing import List, Dict, Optional
from datetime import date
from python_project.domain.models import Event


class ICalendarStore:
    def add_events(self, events: List[Event]) -> None:
        raise NotImplementedError()

    def get_events(self, person: str, on_date: Optional[date] = None) -> List[Event]:
        raise NotImplementedError()

    def get_all_people(self) -> List[str]:
        raise NotImplementedError()


class InMemoryCalendarStore(ICalendarStore):
    def __init__(self) -> None:
        # index: person -> date -> list[Event]
        self._index: Dict[str, Dict[date, List[Event]]] = {}

    def add_events(self, events: List[Event]) -> None:
        for ev in events:
            person = ev.person
            ev_date = ev.start.date()
            self._index.setdefault(person, {}).setdefault(ev_date, []).append(ev)

    def get_events(self, person: str, on_date: Optional[date] = None) -> List[Event]:
        person_idx = self._index.get(person, {})
        if on_date:
            return list(person_idx.get(on_date, []))
        # return all events for the person across dates
        result: List[Event] = []
        for evs in person_idx.values():
            result.extend(evs)
        return result

    def get_all_people(self) -> List[str]:
        return list(self._index.keys())
