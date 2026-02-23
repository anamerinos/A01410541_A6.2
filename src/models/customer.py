"""Customer Model"""

from __future__ import annotations

from dataclasses import dataclass
from typing import Any, Dict


@dataclass(frozen=True)
class Customer:
    """Represents a customer."""

    customer_id: str
    name: str
    email: str

    def to_dict(self) -> Dict[str, Any]:
        """Serialize to dict."""
        return {
            "customer_id": self.customer_id,
            "name": self.name,
            "email": self.email,
        }

    @staticmethod
    def from_dict(data: Dict[str, Any]) -> "Customer":
        """Deserialize from dict."""
        customer_id = str(data["customer_id"])
        name = str(data["name"])
        email = str(data["email"])

        if "@" not in email:
            raise ValueError("email must contain '@'")

        return Customer(customer_id=customer_id, name=name, email=email)
