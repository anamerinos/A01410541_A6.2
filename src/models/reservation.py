"""Reservation Model"""

from __future__ import annotations

from dataclasses import dataclass
from typing import Any, Dict


@dataclass(frozen=True)
class Reservation:
    """Reservation between a customer and a hotel."""

    reservation_id: str
    customer_id: str
    hotel_id: str
    nights: int

    def to_dict(self) -> Dict[str, Any]:
        """Serialize to dict."""
        return {
            "reservation_id": self.reservation_id,
            "customer_id": self.customer_id,
            "hotel_id": self.hotel_id,
            "nights": self.nights,
        }

    @staticmethod
    def from_dict(data: Dict[str, Any]) -> "Reservation":
        """Deserialize from dict."""
        reservation_id = str(data["reservation_id"])
        customer_id = str(data["customer_id"])
        hotel_id = str(data["hotel_id"])
        nights = int(data["nights"])

        if nights <= 0:
            raise ValueError("nights must be > 0")

        return Reservation(
            reservation_id=reservation_id,
            customer_id=customer_id,
            hotel_id=hotel_id,
            nights=nights,
        )
