"""Fill the database with fictional demo data."""
import sys
from datetime import date, timedelta

from common.config import ConfigError, load_config
from common.security import Vault
from services.registration import RegistrationService

DEMO_CODE = "DEMO-UMRAH"


def seed(service: RegistrationService) -> bool:
    """Return False if the demo trip already exists."""
    if any(t["code"] == DEMO_CODE for t in service.list_trips()):
        return False
    start = date.today() + timedelta(days=60)
    end = start + timedelta(days=15)
    middle = start + timedelta(days=7)
    trip = service.create_trip(DEMO_CODE, start, end, add_guide=True)
    group_a = service.add_group(trip, "الفوج أ")
    group_b = service.add_group(trip, "الفوج ب")
    makkah = service.add_accommodation(trip, "فندق تجريبي 1", "مكة المكرمة", start, middle)
    madinah = service.add_accommodation(trip, "فندق تجريبي 2", "المدينة المنورة", middle, end)
    men = service.add_room(makkah, "101", "DOUBLE", category="men")
    women = service.add_room(makkah, "102", "TRIPLE", category="women")
    family = service.add_room(makkah, "103", "QUADRUPLE", category="family")
    men_2 = service.add_room(madinah, "201", "QUINTUPLE", category="men")
    women_2 = service.add_room(madinah, "202", "QUADRUPLE", category="women")

    expiry = end + timedelta(days=900)
    people = [
        ("TESTA", "KARIM", "M", "X0000001", group_a),
        ("TESTB", "YACINE", "M", "X0000002", group_a),
        ("TESTC", "AMINA", "F", "X0000003", group_a),
        ("TESTD", "SARA", "F", "X0000004", group_b),
        ("TESTE", "OMAR", "M", "X0000005", group_b),
        ("TESTE", "LINA", "F", "X0000006", group_b),
    ]
    ids = []
    agencies = ("تلمسان", "تلمسان", "غليزان", "وهران", "وهران", "برحال")
    for (surname, given, sex, number, group), agency in zip(people, agencies):
        ids.append(service.save_pilgrim(trip, {
            "agency": agency, "name": f"{surname} {given}", "sex": sex, "groupId": str(group),
            "hotel": "جوهرة المحبة", "roomType": "رباعية", "price": "195000", "pay1": "100000",
            "passportNumber": number, "surname": surname, "givenNames": given,
            "nationality": "DZA", "birthDate": "1980-01-01", "expiryDate": expiry.isoformat()}))
    karim, yacine, amina, sara, omar, lina = ids
    for room, pilgrim in ((men, karim), (men, yacine), (women, amina), (women, sara),
                          (family, omar), (family, lina)):
        service.assign_room(makkah, room, pilgrim)
    for room, pilgrim in ((men_2, karim), (men_2, yacine), (men_2, omar),
                          (women_2, amina), (women_2, sara), (women_2, lina)):
        service.assign_room(madinah, room, pilgrim)
    return True


if __name__ == "__main__":
    try:
        cfg = load_config("local")
    except ConfigError as exc:
        sys.exit(f"Configuration error: {exc}")
    created = seed(RegistrationService(cfg.db_path, Vault(cfg.secret), cfg.validity_days))
    print("Demo data added." if created else "Demo data already exists; nothing changed.")
