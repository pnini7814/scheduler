from __future__ import annotations
from datetime import time
from typing import Iterable, List
from python_project.domain.models import TimeRange


class IOutputFormatter:
    def format(self, slots: Iterable[time]) -> str:
        raise NotImplementedError()


class StartTimeFormatter(IOutputFormatter):
    def format(self, slots: Iterable[time]) -> str:
        lines: List[str] = []
        for t in slots:
            lines.append(t.strftime("%H:%M"))
        return "\n".join(lines)


class RangeFormatter(IOutputFormatter):
    def format(self, ranges: Iterable[TimeRange]) -> str:
        lines: List[str] = []
        for r in ranges:
            start = r.start.strftime("%H:%M")
            end = r.end.strftime("%H:%M")
            lines.append(f"{start}-{end}")
        return "\n".join(lines)
