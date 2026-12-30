import os
import unittest

from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch
from streamlit.testing.v1 import AppTest


class DashboardTests(unittest.TestCase):

    def test_dashboard_loads(self):
        app_path = (
            Path(__file__).resolve().parents[1]
            / "app.py"
        )

        with TemporaryDirectory() as temp_dir:
            db_path = Path(temp_dir) / "test.db"

            with patch.dict(
                os.environ,
                {"AGROTWIN_DB_PATH": str(db_path)}
            ):
                app = AppTest.from_file(str(app_path))
                app.run()

                self.assertEqual(len(app.exception), 0)
                self.assertIn(
                    "AgroTwin AI",
                    app.title[0].value
                )
                self.assertTrue(db_path.exists())


if __name__ == "__main__":
    unittest.main()