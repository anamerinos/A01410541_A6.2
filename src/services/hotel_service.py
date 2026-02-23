"""Hotel service (CRUD + availability updates)."""

from __future__ import annotations

from dataclasses import replace
from typing import List, Optional
from uuid import uuid4

from src.models.hotel import Hotel
from src.storage.json_store import JsonStore


class HotelService:
    """Business logic for hotels."""

    def __init__(self, store: JsonStore[Hotel]) -> None:
        self._store = store

    def create_hotel(
            self,
            name: str,
            location: str,
            total_rooms: int) -> Hotel:
        """Create and persist a hotel."""
        if total_rooms < 0:
            raise ValueError("total_rooms must be >= 0")

        hotels = self._store.read_all()
        hotel = Hotel(
            hotel_id=str(uuid4()),
            name=name,
            location=location,
            total_rooms=total_rooms,
            available_rooms=total_rooms,
        )
        hotels.append(hotel)
        self._store.write_all(hotels)
        return hotel

    def list_hotels(self) -> List[Hotel]:
        """List all hotels."""
        return self._store.read_all()

    def get_hotel(self, hotel_id: str) -> Optional[Hotel]:
        """Get hotel by id."""
        hotels = self._store.read_all()
        return next((h for h in hotels if h.hotel_id == hotel_id), None)

    def delete_hotel(self, hotel_id: str) -> bool:
        """Delete hotel by id. Returns True if deleted."""
        hotels = self._store.read_all()
        new_hotels = [h for h in hotels if h.hotel_id != hotel_id]
        if len(new_hotels) == len(hotels):
            return False
        self._store.write_all(new_hotels)
        return True

    def modify_hotel(
        self,
        hotel_id: str,
        name: str | None = None,
        location: str | None = None,
        total_rooms: int | None = None,
    ) -> Optional[Hotel]:
        """Modify a hotel and persist changes."""
        hotels = self._store.read_all()
        updated: Optional[Hotel] = None

        for idx, hotel in enumerate(hotels):
            if hotel.hotel_id != hotel_id:
                continue

            new_total = hotel.total_rooms \
                if total_rooms is None \
                else total_rooms
            if new_total < 0:
                raise ValueError("total_rooms must be >= 0")

            used_rooms = hotel.total_rooms - hotel.available_rooms
            if new_total < used_rooms:
                raise ValueError("total_rooms cannot be less than used rooms")

            new_available = new_total - used_rooms

            updated = replace(
                hotel,
                name=hotel.name if name is None else name,
                location=hotel.location if location is None else location,
                total_rooms=new_total,
                available_rooms=new_available,
            )
            hotels[idx] = updated
            break

        if updated is not None:
            self._store.write_all(hotels)

        return updated

    def decrement_availability(self, hotel_id: str) -> bool:
        """Reserve a room (available_rooms - 1)."""
        hotels = self._store.read_all()
        for idx, hotel in enumerate(hotels):
            if hotel.hotel_id != hotel_id:
                continue
            if hotel.available_rooms <= 0:
                return False
            hotels[idx] = replace(
                hotel,
                available_rooms=hotel.available_rooms - 1,
            )
            self._store.write_all(hotels)
            return True
        return False

    def increment_availability(self, hotel_id: str) -> bool:
        """Cancel reservation effect (available_rooms + 1)."""
        hotels = self._store.read_all()
        for idx, hotel in enumerate(hotels):
            if hotel.hotel_id != hotel_id:
                continue
            if hotel.available_rooms >= hotel.total_rooms:
                return False
            hotels[idx] = replace(
                hotel,
                available_rooms=hotel.available_rooms + 1,
            )
            self._store.write_all(hotels)
            return True
        return False
