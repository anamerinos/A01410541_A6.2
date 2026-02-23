# pylint: disable=consider-using-with
"""Tests for ReservationService."""

from __future__ import annotations

import tempfile
import unittest
from pathlib import Path

from src.models.customer import Customer
from src.models.hotel import Hotel
from src.models.reservation import Reservation
from src.services.customer_service import CustomerService
from src.services.hotel_service import HotelService
from src.services.reservation_service import ReservationService
from src.storage.json_store import JsonStore


# pylint: disable=duplicate-code
class TestReservationService(unittest.TestCase):
    """Reservation service tests."""

    def setUp(self) -> None:
        """Create temporary stores and service instances."""
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)

        data_dir = Path(self.tmp.name)

        hotel_store = JsonStore[Hotel](
            path=data_dir / "hotels.json",
            from_dict=Hotel.from_dict,
            to_dict=lambda h: h.to_dict(),
        )
        customer_store = JsonStore[Customer](
            path=data_dir / "customers.json",
            from_dict=Customer.from_dict,
            to_dict=lambda c: c.to_dict(),
        )
        reservation_store = JsonStore[Reservation](
            path=data_dir / "reservations.json",
            from_dict=Reservation.from_dict,
            to_dict=lambda r: r.to_dict(),
        )

        self.hotels = HotelService(hotel_store)
        self.customers = CustomerService(customer_store)
        self.reservations = ReservationService(
            reservation_store,
            self.hotels,
            self.customers,
        )

        self.hotel = self.hotels.create_hotel("Tec", "MTY", 1)
        self.customer = self.customers.create_customer(
            "Ana",
            "ana@example.com")

    def test_create_and_cancel(self) -> None:
        """Should create and cancel a reservation and restore availability."""
        reservation = self.reservations.create_reservation(
            self.customer.customer_id,
            self.hotel.hotel_id,
            2,
        )
        self.assertEqual(
            len(
                self.reservations.list_reservations()),
            1)

        self.assertTrue(
            self.reservations.cancel_reservation(
                reservation.reservation_id))
        self.assertEqual(len(self.reservations.list_reservations()), 0)

        hotel = self.hotels.get_hotel(self.hotel.hotel_id)
        self.assertIsNotNone(hotel)
        self.assertEqual(hotel.available_rooms, 1)

    def test_no_rooms_available(self) -> None:
        """Should raise ValueError if no rooms are available."""
        self.reservations.create_reservation(
            self.customer.customer_id,
            self.hotel.hotel_id,
            1,
        )
        with self.assertRaises(ValueError):
            self.reservations.create_reservation(
                self.customer.customer_id,
                self.hotel.hotel_id,
                1,
            )

    def test_cancel_nonexistent(self) -> None:
        """Should return False when cancelling a non-existent reservation."""
        self.assertFalse(self.reservations.cancel_reservation("nope"))
