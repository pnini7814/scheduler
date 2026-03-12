import sys
import pathlib
from datetime import datetime, timedelta

ROOT = pathlib.Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from python_project.domain.models import TimeRange


def test_timerange_helpers():
    a = TimeRange(datetime(2020, 1, 1, 9, 0), datetime(2020, 1, 1, 10, 0))
    b = TimeRange(datetime(2020, 1, 1, 9, 30), datetime(2020, 1, 1, 11, 0))

    assert a.duration() == timedelta(hours=1)
    assert a.overlaps(b)
    m = a.merge(b)
    assert m.start == datetime(2020, 1, 1, 9, 0)
    assert m.end == datetime(2020, 1, 1, 11, 0)
    assert m.contains(datetime(2020, 1, 1, 9, 0))
    assert not m.contains(datetime(2020, 1, 1, 11, 0))
