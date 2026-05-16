from datetime import datetime
from backend.data_store import load_bookings, save_bookings, generate_booking_id
from backend.vehicle_loader import get_vehicle_by_id, update_vehicle_availability


def create_booking(
    vehicle_id: str,
    customer_name: str,
    customer_phone: str,
    service_type: str,
    preferred_date: str,
) -> dict:
    vehicle = get_vehicle_by_id(vehicle_id)
    if not vehicle:
        return {"success": False, "message": f"Vehicle {vehicle_id} not found.", "data": None}

    if str(vehicle.get("availability", "")).strip() != "Available":
        return {"success": False, "message": f"Vehicle {vehicle_id} is not available for booking.", "data": None}

    bookings = load_bookings()
    booking_id = generate_booking_id()
    while booking_id in bookings:
        booking_id = generate_booking_id()

    booking = {
        "booking_id": booking_id,
        "vehicle_id": vehicle_id,
        "vehicle_make": vehicle.get("make", ""),
        "vehicle_model": vehicle.get("model", ""),
        "vehicle_year": vehicle.get("year", ""),
        "registration": vehicle.get("registration", ""),
        "customer_name": customer_name,
        "customer_phone": customer_phone,
        "service_type": service_type,
        "preferred_date": preferred_date,
        "price": vehicle.get("price_per_service", 0),
        "status": "Confirmed",
        "created_at": datetime.now().isoformat(),
        "updated_at": datetime.now().isoformat(),
        "cancellation_reason": "",
    }

    bookings[booking_id] = booking
    save_bookings(bookings)
    update_vehicle_availability(vehicle_id, "Booked")

    return {
        "success": True,
        "message": f"Booking confirmed! Your booking ID is {booking_id}.",
        "data": booking,
    }


def enquire_booking(booking_id: str) -> dict:
    bookings = load_bookings()
    booking = bookings.get(booking_id.strip().upper())
    if not booking:
        return {"success": False, "message": f"No booking found with ID {booking_id}.", "data": None}
    return {"success": True, "message": "Booking found.", "data": booking}


def enquire_by_vehicle(vehicle_id: str) -> list[dict]:
    bookings = load_bookings()
    return [b for b in bookings.values() if b.get("vehicle_id", "").upper() == vehicle_id.strip().upper()]


def get_all_bookings() -> list[dict]:
    return list(load_bookings().values())


def cancel_booking(booking_id: str, reason: str = "") -> dict:
    bookings = load_bookings()
    booking_id = booking_id.strip().upper()
    booking = bookings.get(booking_id)
    if not booking:
        return {"success": False, "message": f"No booking found with ID {booking_id}.", "data": None}

    if booking.get("status") == "Cancelled":
        return {"success": False, "message": f"Booking {booking_id} is already cancelled.", "data": booking}

    booking["status"] = "Cancelled"
    booking["cancellation_reason"] = reason
    booking["updated_at"] = datetime.now().isoformat()
    bookings[booking_id] = booking
    save_bookings(bookings)

    update_vehicle_availability(booking["vehicle_id"], "Available")

    return {
        "success": True,
        "message": f"Booking {booking_id} has been successfully cancelled.",
        "data": booking,
    }


def reschedule_booking(booking_id: str, new_date: str, new_time: str = "") -> dict:
    bookings = load_bookings()
    booking_id = booking_id.strip().upper()
    booking = bookings.get(booking_id)
    if not booking:
        return {"success": False, "message": f"No booking found with ID {booking_id}.", "data": None}

    if booking.get("status") == "Cancelled":
        return {"success": False, "message": f"Cannot reschedule a cancelled booking ({booking_id}).", "data": None}

    old_date = booking.get("preferred_date", "")
    booking["preferred_date"] = new_date if not new_time else f"{new_date} {new_time}"
    booking["updated_at"] = datetime.now().isoformat()
    bookings[booking_id] = booking
    save_bookings(bookings)

    return {
        "success": True,
        "message": f"Booking {booking_id} rescheduled from {old_date} to {booking['preferred_date']}.",
        "data": booking,
    }
