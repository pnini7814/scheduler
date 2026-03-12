"""
This is the App entry point
"""
from datetime import timedelta
from python_project.services import DataService, CalendarService


def main():
    """Main entry point for the application"""
    data_service = DataService()
    data_service.load()

    calendar_service = CalendarService(data_service)
    ranges = calendar_service.find_available_ranges(
        ["Alice", "Bob"],
        timedelta(hours=2)
    )

    from output.formatters import RangeFormatter
    print(RangeFormatter().format(ranges))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
