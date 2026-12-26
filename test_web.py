import tempfile
import unittest
from unittest.mock import patch
import app


class WebTests(unittest.TestCase):
    def test_pages(self):
        with tempfile.TemporaryDirectory() as folder, patch.object(
            app, "DATABASE_FILE", folder + "/test.db"
        ), app.app.test_client() as client:
            app.initialize_database()
            client.post("/patients/add", data=dict(patient_id="DEMO", patient_name="Demo", age=25))
            self.assertIsNotNone(app.get_patient("DEMO"))
            for route in ("/", "/patients", "/exercises", "/progress"):
                self.assertEqual(client.get(route).status_code, 200, route)
            response = client.post("/start-exercise", data=dict(
                patient_id="DEMO", exercise=app.EXERCISES[0]["name"]
            ), follow_redirects=True)
            self.assertEqual(response.request.path, "/live-detection")
            self.assertEqual(response.status_code, 200)
