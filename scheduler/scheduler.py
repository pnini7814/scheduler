from __future__ import annotations
from abc import ABC
from datetime import date, time, timedelta, datetime
from typing import List, Optional
from python_project.domain.models import Event, TimeRange
from store.store import ICalendarStore


class IScheduler(ABC):
    def find_available_slots(self, person_list: List[str], event_duration: timedelta, on_date: Optional[date] = None) -> List[time]:
        raise NotImplementedError()


class AvailabilityScheduler(IScheduler):
    def __init__(self, store: ICalendarStore, day_start: time = time(7, 0), day_end: time = time(19, 0), granularity: timedelta = timedelta(minutes=1)) -> None:
        self.store = store
        self.day_start = day_start
        self.day_end = day_end
        self.granularity = granularity

    def find_available_slots(self, person_list: List[str], event_duration: timedelta, on_date: Optional[date] = None) -> List[time]:
        from datetime import datetime

        if not person_list:
            return []

        target_date = on_date or date.today()
        day_start_dt = datetime.combine(target_date, self.day_start)
        day_end_dt = datetime.combine(target_date, self.day_end)

        # helpers operate on datetime intervals: list[tuple[start, end]]
        def _merge_intervals(intervals: List[tuple]) -> List[tuple]:
            if not intervals:
                return []
            intervals_sorted = sorted(intervals, key=lambda x: x[0])
            merged: List[tuple] = []
            cur_start, cur_end = intervals_sorted[0]
            for s, e in intervals_sorted[1:]:
                if s <= cur_end:
                    cur_end = max(cur_end, e)
                else:
                    merged.append((cur_start, cur_end))
                    cur_start, cur_end = s, e
            merged.append((cur_start, cur_end))
            return merged

        def _invert_intervals(busy: List[tuple], window_start: datetime, window_end: datetime) -> List[tuple]:
            if not busy:
                return [(window_start, window_end)]
            free: List[tuple] = []
            prev = window_start
            for s, e in busy:
                if s > prev:
                    free.append((prev, s))
                prev = max(prev, e)
            if prev < window_end:
                free.append((prev, window_end))
            return free

        def _ceil_to_granularity(dt: datetime, base: datetime, gran: timedelta) -> datetime:
            if gran.total_seconds() <= 0:
                return dt
            delta = dt - base
            rem = delta.total_seconds() % gran.total_seconds()
            if rem == 0:
                return dt
            return dt + timedelta(seconds=(gran.total_seconds() - rem))

        def _intersect_intervals(lists: List[List[tuple]]) -> List[tuple]:
            if not lists:
                return []
            result = lists[0]
            for other in lists[1:]:
                new_res: List[tuple] = []
                i, j = 0, 0
                while i < len(result) and j < len(other):
                    a_start, a_end = result[i]
                    b_start, b_end = other[j]
                    start = max(a_start, b_start)
                    end = min(a_end, b_end)
                    if start < end:
                        new_res.append((start, end))
                    if a_end < b_end:
                        i += 1
                    else:
                        j += 1
                result = new_res
                if not result:
                    break
            return result

        per_person_free: List[List[tuple]] = []
        for person in person_list:
            events = self.store.get_events(person, on_date=target_date)
            busy: List[tuple] = []
            for ev in events:
                ev_start = ev.start
                ev_end = ev.end
                # Only consider events that touch this day window
                if ev_end <= day_start_dt or ev_start >= day_end_dt:
                    continue
                s = max(ev_start, day_start_dt)
                e = min(ev_end, day_end_dt)
                if s < e:
                    busy.append((s, e))
            merged_busy = _merge_intervals(busy)
            free = _invert_intervals(merged_busy, day_start_dt, day_end_dt)
            per_person_free.append(free)

        common_free = _intersect_intervals(per_person_free)
        available_times: List[time] = []
        for free_start, free_end in common_free:
            slot_start = _ceil_to_granularity(free_start, day_start_dt, self.granularity)
            while slot_start + event_duration <= free_end:
                available_times.append(slot_start.time())
                slot_start = slot_start + self.granularity

        # deduplicate and sort
        unique_times = sorted(dict.fromkeys(available_times))
        return unique_times

    def find_available_ranges(self, person_list: List[str], event_duration: timedelta, on_date: Optional[date] = None) -> List[TimeRange]:
        """Return contiguous free ranges (as TimeRange) that can accommodate event_duration."""
        from datetime import datetime

        if not person_list:
            return []

        target_date = on_date or date.today()
        day_start_dt = datetime.combine(target_date, self.day_start)
        day_end_dt = datetime.combine(target_date, self.day_end)

        def _merge_intervals(intervals: List[tuple]) -> List[tuple]:
            if not intervals:
                return []
            intervals_sorted = sorted(intervals, key=lambda x: x[0])
            merged: List[tuple] = []
            cur_start, cur_end = intervals_sorted[0]
            for s, e in intervals_sorted[1:]:
                if s <= cur_end:
                    cur_end = max(cur_end, e)
                else:
                    merged.append((cur_start, cur_end))
                    cur_start, cur_end = s, e
            merged.append((cur_start, cur_end))
            return merged

        def _invert_intervals(busy: List[tuple], window_start: datetime, window_end: datetime) -> List[tuple]:
            if not busy:
                return [(window_start, window_end)]
            free: List[tuple] = []
            prev = window_start
            for s, e in busy:
                if s > prev:
                    free.append((prev, s))
                prev = max(prev, e)
            if prev < window_end:
                free.append((prev, window_end))
            return free

        per_person_free: List[List[tuple]] = []
        for person in person_list:
            events = self.store.get_events(person, on_date=target_date)
            busy: List[tuple] = []
            for ev in events:
                ev_start = ev.start
                ev_end = ev.end
                if ev_end <= day_start_dt or ev_start >= day_end_dt:
                    continue
                s = max(ev_start, day_start_dt)
                e = min(ev_end, day_end_dt)
                if s < e:
                    busy.append((s, e))
            merged_busy = _merge_intervals(busy)
            free = _invert_intervals(merged_busy, day_start_dt, day_end_dt)
            per_person_free.append(free)

        # intersect free windows across people
        if not per_person_free:
            return []
        result = per_person_free[0]
        for other in per_person_free[1:]:
            new_res: List[tuple] = []
            i = j = 0
            while i < len(result) and j < len(other):
                a_start, a_end = result[i]
                b_start, b_end = other[j]
                start = max(a_start, b_start)
                end = min(a_end, b_end)
                if start < end:
                    new_res.append((start, end))
                if a_end < b_end:
                    i += 1
                else:
                    j += 1
            result = new_res
            if not result:
                break

        ranges: List[TimeRange] = []
        for s, e in result:
            if (e - s) >= event_duration:
                ranges.append(TimeRange(start=s, end=e))

        return ranges

