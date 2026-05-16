import json
import random
from datetime import datetime
from pathlib import Path

BOOKINGS_FILE = "data/bookings.json"


def load_bookings() -> dict:
    path = Path(BOOKINGS_FILE)
    if not path.exists():
        path.parent.mkdir(parents=True, exist_ok=True)
        return {}
    try:
        with open(path, "r") as f:
            return json.load(f)
    except (json.JSONDecodeError, IOError):
        return {}


def save_bookings(bookings: dict) -> None:
    path = Path(BOOKINGS_FILE)
    path.parent.mkdir(parents=True, exist_ok=True)
    with open(path, "w") as f:
        json.dump(bookings, f, indent=2, default=str)


def generate_booking_id() -> str:
    date_str = datetime.now().strftime("%Y%m%d")
    seq = random.randint(1, 9999)
    return f"BK-{date_str}-{seq:04d}"
