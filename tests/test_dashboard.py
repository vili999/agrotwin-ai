import unittest
from pathlib import Path

from streamlit.testing.v1 import AppTest


class DashboardTests(unittest.TestCase):

    def test_dashboard_loads(self):
        app_path = Path(__file__).resolve().parents[1] / "app.py"

        app = AppTest.from_file(str(app_path))
        app.run()

        self.assertEqual(len(app.exception), 0)
        self.assertIn("AgroTwin AI", app.title[0].value)


if __name__ == "__main__":
    unittest.main()