"""Demo runner for Activity 6.2."""

from __future__ import annotations

from pathlib import Path

from src.models.customer import Customer
from src.models.hotel import Hotel
from src.models.reservation import Reservation
from src.services.customer_service import CustomerService
from src.services.hotel_service import HotelService
from src.services.reservation_service import ReservationService
from src.storage.json_store import JsonStore


def build_services(
        data_dir: Path
) -> tuple[HotelService, CustomerService, ReservationService]:
    """Wire services and stores."""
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

    hotels = HotelService(hotel_store)
    customers = CustomerService(customer_store)
    reservations = ReservationService(reservation_store, hotels, customers)
    return hotels, customers, reservations


def main() -> None:
    """Run a small demonstration."""
    data_dir = Path("data")
    hotels, customers, reservations = build_services(data_dir)

    hotel = hotels.create_hotel("Hotel Tec", "Monterrey", 2)
    customer = customers.create_customer("Ana", "ana@example.com")
    reservation = reservations.create_reservation(
        customer.customer_id,
        hotel.hotel_id,
        nights=2)

    print("Hotel:", hotel)
    print("Customer:", customer)
    print("Reservation:", reservation)

    cancelled = reservations.cancel_reservation(reservation.reservation_id)
    print("Cancelled:", cancelled)


if __name__ == "__main__":
    main()
