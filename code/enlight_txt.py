from __future__ import annotations

from datetime import datetime
from pathlib import Path
from typing import Iterator


def iter_enlight_records(path: str | Path) -> Iterator[tuple[datetime, list[list[float]]]]:
    """Yield timestamp and per-channel wavelengths using each row's peak counts."""
    source = Path(path)
    in_data = False
    with source.open("r", encoding="utf-8", errors="replace") as handle:
        for line_number, line in enumerate(handle, 1):
            if line.startswith("Timestamp\t"):
                in_data = True
                continue
            if not in_data or not line.strip():
                continue
            parts = line.rstrip("\r\n").split("\t")
            try:
                timestamp = datetime.strptime(parts[0], "%Y/%m/%d %H:%M:%S.%f")
                raw_counts = [float(value) for value in parts[1:5]]
                counts = [int(value) for value in raw_counts]
                if len(parts) < 5 or any(value < 0 or value != int(value) for value in raw_counts):
                    raise ValueError("invalid channel counts")
                values = [float(value) for value in parts[5:]]
                if len(values) != sum(counts):
                    raise ValueError(f"expected {sum(counts)} wavelengths, found {len(values)}")
                if not all(value == value and abs(value) != float("inf") for value in values):
                    raise ValueError("non-finite wavelength")
            except (ValueError, TypeError, IndexError) as error:
                raise ValueError(f"{source.name}:{line_number}: {error}") from error
            channels = []
            cursor = 0
            for count in counts:
                channels.append(values[cursor:cursor + count])
                cursor += count
            yield timestamp, channels
