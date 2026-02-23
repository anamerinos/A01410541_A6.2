# pylint: disable=consider-using-with
"""Tests for CustomerService."""

from __future__ import annotations

import tempfile
import unittest
from pathlib import Path

from src.models.customer import Customer
from src.services.customer_service import CustomerService
from src.storage.json_store import JsonStore


class TestCustomerService(unittest.TestCase):
    """Customer service tests."""

    def setUp(self) -> None:
        """Create a temporary JSON store and service instance."""
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)

        data_dir = Path(self.tmp.name)
        store = JsonStore[Customer](
            path=data_dir / "customers.json",
            from_dict=Customer.from_dict,
            to_dict=lambda c: c.to_dict(),
        )
        self.svc = CustomerService(store)

    def test_create_get_list(self) -> None:
        """Should create a customer and return it via get/list."""
        customer = self.svc.create_customer("Ana", "ana@example.com")
        self.assertEqual(len(self.svc.list_customers()), 1)
        self.assertIsNotNone(self.svc.get_customer(customer.customer_id))

    def test_modify(self) -> None:
        """Should modify customer fields and persist changes."""
        customer = self.svc.create_customer("Ana", "ana@example.com")
        updated = self.svc.modify_customer(customer.customer_id, name="X")
        self.assertIsNotNone(updated)
        self.assertEqual(updated.name, "X")

    def test_delete(self) -> None:
        """ Delete existing customer, return False for missing id."""
        customer = self.svc.create_customer("Ana", "ana@example.com")
        self.assertTrue(self.svc.delete_customer(customer.customer_id))
        self.assertFalse(self.svc.delete_customer("nope"))
