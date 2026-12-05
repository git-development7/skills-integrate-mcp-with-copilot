import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from fastapi import HTTPException

from src import app as activities_app


class ActivityStorageTests(unittest.TestCase):
    def setUp(self):
        self.temp_dir = tempfile.TemporaryDirectory()
        self.database_path = Path(self.temp_dir.name) / "activities.db"
        self.database_path_patcher = patch.object(
            activities_app, "DATABASE_PATH", self.database_path
        )
        self.database_path_patcher.start()
        activities_app.initialize_database()

    def tearDown(self):
        self.database_path_patcher.stop()
        self.temp_dir.cleanup()

    def test_registration_changes_survive_database_reinitialization(self):
        email = "new.student@mergington.edu"
        activities_app.signup_for_activity("Chess Club", email)
        activities_app.initialize_database()

        activities = activities_app.get_activities()
        self.assertIn(email, activities["Chess Club"]["participants"])

        with self.assertRaises(HTTPException) as duplicate_signup:
            activities_app.signup_for_activity("Chess Club", email)
        self.assertEqual(duplicate_signup.exception.status_code, 400)

        activities_app.unregister_from_activity("Chess Club", email)
        activities_app.initialize_database()
        activities = activities_app.get_activities()
        self.assertNotIn(email, activities["Chess Club"]["participants"])

    def test_initial_activities_are_seeded_once(self):
        activities_app.signup_for_activity(
            "Chess Club", "new.student@mergington.edu"
        )
        activities_app.initialize_database()

        activities = activities_app.get_activities()
        self.assertEqual(len(activities), len(activities_app.initial_activities))
        self.assertIn(
            "new.student@mergington.edu",
            activities["Chess Club"]["participants"],
        )


if __name__ == "__main__":
    unittest.main()
