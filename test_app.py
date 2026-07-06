import json
import tempfile
import unittest
from pathlib import Path

import app as rental_app


class BookingRulesTest(unittest.TestCase):
    def setUp(self):
        self.temp_dir = tempfile.TemporaryDirectory()
        self.original_bookings_file = rental_app.BOOKINGS_FILE
        self.bookings_file = Path(self.temp_dir.name) / "bookings.json"
        self.bookings_file.write_text(json.dumps([
            {
                "id": 1,
                "equipment_id": 1,
                "equipment_name": "Canon DSLR Camera",
                "customer": "Existing Customer",
                "from_date": "2026-01-10",
                "to_date": "2026-01-15",
                "total": 9000.0,
                "status": "confirmed",
            }
        ]))
        rental_app.BOOKINGS_FILE = str(self.bookings_file)
        rental_app.app.config["TESTING"] = True
        self.client = rental_app.app.test_client()

    def tearDown(self):
        rental_app.BOOKINGS_FILE = self.original_bookings_file
        self.temp_dir.cleanup()

    def post_booking(self, equipment_id, from_date, to_date):
        return self.client.post("/api/bookings", json={
            "equipment_id": equipment_id,
            "customer": "Test Customer",
            "from_date": from_date,
            "to_date": to_date,
        })

    def test_blocks_booking_that_starts_before_existing_booking_and_overlaps(self):
        response = self.post_booking(1, "2026-01-08", "2026-01-12")

        self.assertEqual(response.status_code, 409)
        self.assertIn("already booked", response.get_json()["error"])

    def test_same_day_rental_is_billed_as_one_day(self):
        response = self.post_booking(2, "2026-02-01", "2026-02-01")

        self.assertEqual(response.status_code, 201)
        self.assertEqual(response.get_json()["total"], 480.0)

    def test_rejects_booking_for_maintenance_equipment(self):
        response = self.post_booking(3, "2026-02-01", "2026-02-02")

        self.assertEqual(response.status_code, 409)
        self.assertIn("not available", response.get_json()["error"])

    def test_availability_excludes_maintenance_equipment(self):
        response = self.client.get("/api/availability?from=2026-02-01&to=2026-02-02")

        self.assertEqual(response.status_code, 200)
        equipment_names = {item["name"] for item in response.get_json()}
        self.assertNotIn("HD Projector", equipment_names)

    def test_equipment_list_excludes_maintenance_equipment(self):
        response = self.client.get("/api/equipment")

        self.assertEqual(response.status_code, 200)
        equipment_names = {item["name"] for item in response.get_json()}
        self.assertNotIn("HD Projector", equipment_names)


if __name__ == "__main__":
    unittest.main()
