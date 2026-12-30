import unittest

from pathlib import Path
from tempfile import TemporaryDirectory

from agrotwin.database import Database
from agrotwin.simulator import Simulator


class DatabaseTests(unittest.TestCase):

    def setUp(self):
        self.temp_dir = TemporaryDirectory()
        self.addCleanup(self.temp_dir.cleanup)

        self.db_path = Path(self.temp_dir.name) / "test.db"
        self.db = Database(self.db_path)

    def test_database_created(self):
        self.assertTrue(self.db_path.exists())

    def test_save_and_read_measurement(self):
        run_id = self.db.create_run()
        reading = Simulator().step()

        self.db.save_reading(run_id, reading)

        results = self.db.get_readings(run_id)

        self.assertEqual(len(results), 1)
        self.assertEqual(results[0]["minute"], 15)
        self.assertEqual(
            results[0]["soil_moisture_pct"],
            reading.soil_moisture_pct
        )

    def test_simulation_runs_are_separate(self):
        first_run = self.db.create_run()
        second_run = self.db.create_run()

        self.db.save_reading(
            first_run,
            Simulator().step()
        )

        self.assertEqual(
            len(self.db.get_readings(first_run)), 1
        )
        self.assertEqual(
            len(self.db.get_readings(second_run)), 0
        )


if __name__ == "__main__":
    unittest.main()