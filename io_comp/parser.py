from __future__ import annotations
import csv
from datetime import datetime, date, time
from typing import List, Optional
from python_project.domain.models import Event


class ICalendarParser:
    def parse(self, file_path: str) -> List[Event]:
        raise NotImplementedError()


class CsvCalendarParser(ICalendarParser):
    """Parses a CSV with columns: person, subject, start, end[, date]

    Times are expected in HH:MM 24-hour format. If a `date` column is present,
    it should be YYYY-MM-DD; otherwise the parser will assume today's date.
    """

    def parse(self, file_path: str) -> List[Event]:
        events: List[Event] = []
        with open(file_path, newline="", encoding="utf-8") as fh:
            reader = csv.reader(fh)
            for row in reader:
                if not row:
                    continue
                # support either 4 or 5 columns
                if len(row) < 4:
                    raise ValueError(f"Invalid row with fewer than 4 columns: {row}")
                person, subject, start_s, end_s = row[:4]
                date_s = row[4] if len(row) >= 5 else None
                row_date = date.fromisoformat(date_s) if date_s else date.today()
                start_dt = datetime.combine(row_date, datetime.strptime(start_s.strip(), "%H:%M").time())
                end_dt = datetime.combine(row_date, datetime.strptime(end_s.strip(), "%H:%M").time())
                events.append(Event(person=person.strip(), subject=subject.strip(), start=start_dt, end=end_dt))
        return events
