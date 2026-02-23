"""Hotel Model"""

from __future__ import annotations

from dataclasses import dataclass
from typing import Any, Dict


@dataclass(frozen=True)
class Hotel:
    """Represents a hotel with a finite number of rooms."""

    hotel_id: str
    name: str
    location: str
    total_rooms: int
    available_rooms: int

    def to_dict(self) -> Dict[str, Any]:
        """Serialize to dict."""
        return {
            "hotel_id": self.hotel_id,
            "name": self.name,
            "location": self.location,
            "total_rooms": self.total_rooms,
            "available_rooms": self.available_rooms,
        }

    @staticmethod
    def from_dict(data: Dict[str, Any]) -> "Hotel":
        """Deserialize from dict."""
        hotel_id = str(data["hotel_id"])
        name = str(data["name"])
        location = str(data["location"])
        total_rooms = int(data["total_rooms"])
        available_rooms = int(data["available_rooms"])

        if total_rooms < 0:
            raise ValueError("total_rooms must be >= 0")
        if not 0 <= available_rooms <= total_rooms:
            raise ValueError("available_rooms must be within [0, total_rooms]")

        return Hotel(
            hotel_id=hotel_id,
            name=name,
            location=location,
            total_rooms=total_rooms,
            available_rooms=available_rooms,
        )
