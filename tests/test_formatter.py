import sys
import pathlib
from datetime import time

ROOT = pathlib.Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from output.formatters import StartTimeFormatter


def test_start_time_formatter():
    fmt = StartTimeFormatter()
    out = fmt.format([time(9, 0), time(10, 30)])
    assert out == "09:00\n10:30"
