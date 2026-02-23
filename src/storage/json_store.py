"""JSON storage utilities with invalid-data tolerance."""

from __future__ import annotations

import json
from dataclasses import dataclass
from json import JSONDecodeError
from pathlib import Path
from typing import Any, Callable, Dict, Generic, List, TypeVar


T = TypeVar("T")


@dataclass(frozen=True)
class JsonStore(Generic[T]):
    """A JSON list store.

    - Reads/writes a list of dict objects.
    - If invalid data exists, prints an error and continues without crashing.
    """

    path: Path
    from_dict: Callable[[Dict[str, Any]], T]
    to_dict: Callable[[T], Dict[str, Any]]

    def read_all(self) -> List[T]:
        """Read items from file. On error, print and return []"""
        try:
            if not self.path.exists():
                return []

            raw = self.path.read_text(encoding="utf-8")
            data = json.loads(raw)

            if not isinstance(data, list):
                raise ValueError("Root JSON must be a list")

            items: List[T] = []
            for i, element in enumerate(data):
                if not isinstance(element, dict):
                    print(
                        f"[ERROR] Invalid element at index {i}: not an object"
                    )
                    continue
                try:
                    items.append(self.from_dict(element))
                except (KeyError, TypeError, ValueError) as exc:
                    print(f"[ERROR] Invalid object at index {i}: {exc}")
            return items

        except (OSError, JSONDecodeError, ValueError) as exc:
            print(f"[ERROR] Failed to read '{self.path}': {exc}")
            return []

    def write_all(self, items: List[T]) -> None:
        """Write items to file."""
        payload = [self.to_dict(item) for item in items]
        try:
            self.path.parent.mkdir(parents=True, exist_ok=True)
            tmp_path = self.path.with_suffix(self.path.suffix + ".tmp")
            tmp_path.write_text(
                json.dumps(payload, indent=2),
                encoding="utf-8",
            )
            tmp_path.replace(self.path)
        except OSError as exc:
            print(f"[ERROR] Failed to write '{self.path}': {exc}")
