"""CSV input for procbench event logs."""

from __future__ import annotations

import csv
from collections import defaultdict
from datetime import datetime
from os import PathLike

from procbench.event_log import AttributeValue, Event, EventLog, Trace

REQUIRED_COLUMNS = frozenset({"case_id", "activity", "timestamp"})


class CSVLogError(ValueError):
    """Raised when CSV data cannot be represented as an event log."""


def load_csv_event_log(
    path: str | PathLike[str],
    *,
    encoding: str = "utf-8",
) -> EventLog:
    """Load an event log from a CSV file with ISO-8601 timestamps."""

    grouped_events: dict[str, list[tuple[datetime, Event]]] = defaultdict(list)

    with open(path, newline="", encoding=encoding) as csv_file:
        reader = csv.DictReader(csv_file)
        columns = reader.fieldnames
        if columns is None:
            raise CSVLogError("CSV file must contain a header row")
        if len(columns) != len(set(columns)):
            raise CSVLogError("CSV header contains duplicate column names")

        missing = REQUIRED_COLUMNS.difference(columns)
        if missing:
            names = ", ".join(sorted(missing))
            raise CSVLogError(f"CSV is missing required columns: {names}")

        extra_columns = tuple(
            column for column in columns if column not in REQUIRED_COLUMNS
        )
        for row_number, row in enumerate(reader, start=2):
            if None in row:
                raise CSVLogError(f"row {row_number} has more values than columns")

            case_id = _required_value(row, "case_id", row_number)
            activity = _required_value(row, "activity", row_number)
            timestamp_text = _required_value(row, "timestamp", row_number)
            try:
                timestamp = datetime.fromisoformat(timestamp_text)
            except ValueError as error:
                raise CSVLogError(
                    f"row {row_number} has invalid timestamp: {timestamp_text!r}"
                ) from error

            attributes: dict[str, AttributeValue] = {"timestamp": timestamp}
            attributes.update(
                {
                    column: value if isinstance(value := row[column], str) else None
                    for column in extra_columns
                }
            )
            grouped_events[case_id].append((timestamp, Event(activity, attributes)))

    traces: list[Trace] = []
    for case_id, timestamped_events in grouped_events.items():
        try:
            timestamped_events.sort(key=lambda item: item[0])
        except TypeError as error:
            raise CSVLogError(
                f"case {case_id!r} mixes timezone-aware and naive timestamps"
            ) from error
        traces.append(
            Trace(
                (event for _, event in timestamped_events),
                {"case_id": case_id},
            )
        )

    return EventLog(traces)


def _required_value(
    row: dict[str | None, str | list[str] | None],
    column: str,
    row_number: int,
) -> str:
    value = row[column]
    if not isinstance(value, str) or not value.strip():
        raise CSVLogError(f"row {row_number} has empty {column!r}")
    return value.strip()
