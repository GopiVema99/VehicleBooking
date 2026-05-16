import pandas as pd
import openpyxl
from pathlib import Path


SAMPLE_VEHICLES = [
    {"vehicle_id": "V001", "make": "Toyota", "model": "Camry", "year": 2022, "registration": "ABC-1234",
     "service_types": "Oil Change, Tyre Rotation, Full Service", "availability": "Available", "price_per_service": 120},
    {"vehicle_id": "V002", "make": "Honda", "model": "Civic", "year": 2021, "registration": "XYZ-5678",
     "service_types": "Brake Inspection, Full Service, AC Service", "availability": "Available", "price_per_service": 150},
    {"vehicle_id": "V003", "make": "Ford", "model": "Ranger", "year": 2023, "registration": "DEF-9012",
     "service_types": "Full Service, Transmission Check", "availability": "Booked", "price_per_service": 200},
    {"vehicle_id": "V004", "make": "Mazda", "model": "CX-5", "year": 2020, "registration": "GHI-3456",
     "service_types": "Oil Change, Full Service, Tyre Rotation", "availability": "Available", "price_per_service": 130},
    {"vehicle_id": "V005", "make": "Hyundai", "model": "Tucson", "year": 2022, "registration": "JKL-7890",
     "service_types": "AC Service, Brake Inspection, Oil Change", "availability": "Available", "price_per_service": 140},
    {"vehicle_id": "V006", "make": "Nissan", "model": "X-Trail", "year": 2021, "registration": "MNO-2345",
     "service_types": "Full Service, Tyre Rotation, Brake Inspection", "availability": "Available", "price_per_service": 160},
    {"vehicle_id": "V007", "make": "Kia", "model": "Sportage", "year": 2023, "registration": "PQR-6789",
     "service_types": "Oil Change, AC Service, Full Service", "availability": "Available", "price_per_service": 145},
    {"vehicle_id": "V008", "make": "Volkswagen", "model": "Tiguan", "year": 2022, "registration": "STU-0123",
     "service_types": "Transmission Check, Full Service, Brake Inspection", "availability": "Available", "price_per_service": 180},
    {"vehicle_id": "V009", "make": "BMW", "model": "X3", "year": 2021, "registration": "VWX-4567",
     "service_types": "Full Service, Oil Change, AC Service", "availability": "Booked", "price_per_service": 250},
    {"vehicle_id": "V010", "make": "Mercedes", "model": "GLC", "year": 2023, "registration": "YZA-8901",
     "service_types": "Full Service, Transmission Check, Brake Inspection", "availability": "Available", "price_per_service": 280},
]

_vehicles_cache: list[dict] = []


def create_sample_excel_if_missing(filepath: str = "data/vehicles.xlsx") -> None:
    path = Path(filepath)
    if path.exists():
        return
    path.parent.mkdir(parents=True, exist_ok=True)
    df = pd.DataFrame(SAMPLE_VEHICLES)
    df.to_excel(filepath, index=False)


def load_vehicles(filepath: str = "data/vehicles.xlsx") -> list[dict]:
    global _vehicles_cache
    create_sample_excel_if_missing(filepath)
    try:
        df = pd.read_excel(filepath, dtype={"vehicle_id": str, "registration": str})
        _vehicles_cache = df.to_dict(orient="records")
        return _vehicles_cache
    except Exception as e:
        return []


def get_available_vehicles() -> list[dict]:
    return [v for v in _vehicles_cache if str(v.get("availability", "")).strip() == "Available"]


def get_vehicle_by_id(vehicle_id: str) -> dict | None:
    for v in _vehicles_cache:
        if str(v.get("vehicle_id", "")).strip().upper() == vehicle_id.strip().upper():
            return v
    return None


def update_vehicle_availability(vehicle_id: str, availability: str) -> bool:
    for v in _vehicles_cache:
        if str(v.get("vehicle_id", "")).strip().upper() == vehicle_id.strip().upper():
            v["availability"] = availability
            return True
    return False
