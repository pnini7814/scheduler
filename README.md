# Comp In-Office Coding Evaluation — Python starter

This folder contains the Python starter implementation for the calendar take-home exercise.

## Summary

The application finds available time ranges (within a single day) for a given set of people and a requested meeting duration. The sample data is in `resources/calendar.csv` and example usage and tests live inside this folder.

## Requirements

- Python 3.8 or newer

## Setup

From the repository root or directly from this folder, install dependencies and (optionally) the package:

```powershell
cd python-project
pip install -r requirements.txt
pip install -e .
```

## Run the example

Run the example script which prints available ranges for a hard-coded example:

```powershell
python -m io_comp.app
```

If installed in editable mode, the console script `comp-calendar` is available (see `setup.py`):

```powershell
comp-calendar
```

## CLI usage

The project exposes a CLI via `python_project.cli`. Example invocation:

```powershell
python -m python_project.cli --file resources/calendar.csv --people "Alice,Jack" --duration 60
```

Options (from `python_project/cli.py`):
- `--file` : Path to calendar CSV (default: `resources/calendar.csv`)
- `--people` : Comma-separated people names (default: all people from CSV)
- `--duration` : Meeting duration in minutes (default: 30)
- `--date` : Optional date `YYYY-MM-DD` (events are single-day entries)

## Tests

Run the test-suite from this folder:

```powershell
pytest
```

## Project layout

- `io_comp/` : Example application entry point (`io_comp.app:main`)
- `python_project/` : CLI and services used by the app (`cli.py`, `services.py`, domain models)
- `output/` : Formatters used to print ranges
- `resources/` : Sample `calendar.csv`
- `tests/` : Unit tests
- `requirements.txt` and `setup.py`

## Notes

- The console script defined in `setup.py` is `comp-calendar` and points to `io_comp.app:main`.
- Default meeting duration used by the CLI is 30 minutes unless overridden with `--duration`.

If you want, I can now run the tests or adjust any wording (Hebrew/English) in this README.
