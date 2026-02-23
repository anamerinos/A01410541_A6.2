# pylint: disable=consider-using-with
"""Tests for HotelService."""

from __future__ import annotations

import tempfile
import unittest
from pathlib import Path

from src.models.hotel import Hotel
from src.services.hotel_service import HotelService
from src.storage.json_store import JsonStore


class TestHotelService(unittest.TestCase):
    """Hotel service tests."""

    def setUp(self) -> None:
        """Create a temporary JSON store and service instance."""
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)

        data_dir = Path(self.tmp.name)
        store = JsonStore[Hotel](
            path=data_dir / "hotels.json",
            from_dict=Hotel.from_dict,
            to_dict=lambda h: h.to_dict(),
        )
        self.svc = HotelService(store)

    def test_create_get_list(self) -> None:
        """Should create a hotel and return it via get/list."""
        hotel = self.svc.create_hotel("A", "B", 3)

        self.assertIsNotNone(self.svc.get_hotel(hotel.hotel_id))
        self.assertEqual(len(self.svc.list_hotels()), 1)

    def test_modify(self) -> None:
        """Should modify hotel fields and persist changes."""
        hotel = self.svc.create_hotel("A", "B", 3)

        updated = self.svc.modify_hotel(
            hotel.hotel_id,
            name="X",
            total_rooms=5,
        )

        self.assertIsNotNone(updated)
        self.assertEqual(updated.name, "X")
        self.assertEqual(updated.total_rooms, 5)
        self.assertEqual(updated.available_rooms, 5)

    def test_delete(self) -> None:
        """Should delete an existing hotel and return False for missing id."""
        hotel = self.svc.create_hotel("A", "B", 3)

        self.assertTrue(self.svc.delete_hotel(hotel.hotel_id))
        self.assertFalse(self.svc.delete_hotel("nope"))

    def test_availability(self) -> None:
        """Should decrement/increment availability within valid bounds."""
        hotel = self.svc.create_hotel("A", "B", 1)

        self.assertTrue(self.svc.decrement_availability(hotel.hotel_id))
        self.assertFalse(self.svc.decrement_availability(hotel.hotel_id))
        self.assertTrue(self.svc.increment_availability(hotel.hotel_id))
        self.assertFalse(self.svc.increment_availability(hotel.hotel_id))
