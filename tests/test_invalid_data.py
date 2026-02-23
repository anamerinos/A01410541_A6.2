"""Tests for invalid data handling."""

from __future__ import annotations

import io
import tempfile
import unittest
from contextlib import redirect_stdout
from pathlib import Path

from src.models.hotel import Hotel
from src.storage.json_store import JsonStore


class TestInvalidData(unittest.TestCase):
    """Invalid file handling tests."""

    def test_invalid_json_returns_empty_and_continues(self) -> None:
        """Invalid JSON should return [] and print an error message."""
        with tempfile.TemporaryDirectory() as tmpdir:
            path = Path(tmpdir) / "hotels.json"
            path.write_text("{not valid json", encoding="utf-8")

            store = JsonStore[Hotel](
                path=path,
                from_dict=Hotel.from_dict,
                to_dict=lambda h: h.to_dict(),
            )

            buf = io.StringIO()
            with redirect_stdout(buf):
                hotels = store.read_all()

            self.assertEqual(hotels, [])
            self.assertIn("[ERROR]", buf.getvalue())

    def test_invalid_objects_are_skipped(self) -> None:
        """Invalid objects should be skipped while valid ones are loaded."""
        with tempfile.TemporaryDirectory() as tmpdir:
            path = Path(tmpdir) / "hotels.json"
            payload = (
                '[{"hotel_id":"1","name":"A","location":"B",'
                '"total_rooms":2,"available_rooms":2},'
                '{"hotel_id":"2","name":"Bad","location":"X",'
                '"total_rooms":-1,"available_rooms":0}]'
            )
            path.write_text(payload, encoding="utf-8")

            store = JsonStore[Hotel](
                path=path,
                from_dict=Hotel.from_dict,
                to_dict=lambda h: h.to_dict(),
            )

            buf = io.StringIO()
            with redirect_stdout(buf):
                hotels = store.read_all()

            self.assertEqual(len(hotels), 1)
            self.assertIn("[ERROR]", buf.getvalue())
