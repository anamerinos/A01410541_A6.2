"""Reservation service (create/cancel)."""

from __future__ import annotations

from typing import List, Optional
from uuid import uuid4

from src.models.reservation import Reservation
from src.services.customer_service import CustomerService
from src.services.hotel_service import HotelService
from src.storage.json_store import JsonStore


class ReservationService:
    """Business logic for reservations."""

    def __init__(
        self,
        store: JsonStore[Reservation],
        hotel_service: HotelService,
        customer_service: CustomerService,
    ) -> None:
        self._store = store
        self._hotels = hotel_service
        self._customers = customer_service

    def list_reservations(self) -> List[Reservation]:
        """List all reservations."""
        return self._store.read_all()

    def get_reservation(self, reservation_id: str) -> Optional[Reservation]:
        """Get reservation by id."""
        reservations = self._store.read_all()
        return next(
            (r for r in reservations if r.reservation_id == reservation_id),
            None,
        )

    def create_reservation(
        self,
        customer_id: str,
        hotel_id: str,
        nights: int,
    ) -> Reservation:
        """Create reservation if entities exist and rooms available."""
        if nights <= 0:
            raise ValueError("nights must be > 0")

        if self._customers.get_customer(customer_id) is None:
            raise ValueError("customer does not exist")
        if self._hotels.get_hotel(hotel_id) is None:
            raise ValueError("hotel does not exist")

        if not self._hotels.decrement_availability(hotel_id):
            raise ValueError("no available rooms")

        reservations = self._store.read_all()
        reservation = Reservation(
            reservation_id=str(uuid4()),
            customer_id=customer_id,
            hotel_id=hotel_id,
            nights=nights,
        )
        reservations.append(reservation)
        self._store.write_all(reservations)
        return reservation

    def cancel_reservation(self, reservation_id: str) -> bool:
        """Cancel reservation and restore hotel availability."""
        target = self.get_reservation(reservation_id)
        if target is None:
            return False

        reservations = self._store.read_all()
        new_reservations = [
            r for r in reservations if r.reservation_id != reservation_id
        ]
        self._store.write_all(new_reservations)

        self._hotels.increment_availability(target.hotel_id)
        return True
