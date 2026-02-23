"""Customer service (CRUD)."""

from __future__ import annotations

from dataclasses import replace
from typing import List, Optional
from uuid import uuid4

from src.models.customer import Customer
from src.storage.json_store import JsonStore


class CustomerService:
    """Business logic for customers."""

    def __init__(self, store: JsonStore[Customer]) -> None:
        self._store = store

    def create_customer(self, name: str, email: str) -> Customer:
        """Create and persist a customer."""
        if "@" not in email:
            raise ValueError("email must contain '@'")

        customers = self._store.read_all()

        customer = Customer(
            customer_id=str(uuid4()),
            name=name,
            email=email,
        )

        customers.append(customer)
        self._store.write_all(customers)
        return customer

    def list_customers(self) -> List[Customer]:
        """List all customers."""
        return self._store.read_all()

    def get_customer(self, customer_id: str) -> Optional[Customer]:
        """Get customer by id."""
        customers = self._store.read_all()
        return next(
            (c for c in customers if c.customer_id == customer_id),
            None,
        )

    def delete_customer(self, customer_id: str) -> bool:
        """Delete customer by id."""
        customers = self._store.read_all()
        new_customers = [
            c for c in customers if c.customer_id != customer_id
        ]
        if len(new_customers) == len(customers):
            return False

        self._store.write_all(new_customers)
        return True

    def modify_customer(
        self,
        customer_id: str,
        name: str | None = None,
        email: str | None = None,
    ) -> Optional[Customer]:
        """Modify a customer and persist changes."""
        if email is not None and "@" not in email:
            raise ValueError("email must contain '@'")

        customers = self._store.read_all()
        updated: Optional[Customer] = None

        for idx, customer in enumerate(customers):
            if customer.customer_id != customer_id:
                continue

            updated = replace(
                customer,
                name=customer.name if name is None else name,
                email=customer.email if email is None else email,
            )
            customers[idx] = updated
            break

        if updated is not None:
            self._store.write_all(customers)

        return updated
