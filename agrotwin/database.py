import sqlite3

from contextlib import closing
from pathlib import Path
from agrotwin.simulator import Reading


DEFAULT_DB_PATH = (
    Path(__file__).resolve().parents[1]
    / "data"
    / "agrotwin.db"
)


class Database:

    def __init__(self, path=DEFAULT_DB_PATH):
        self.path = Path(path)
        self.path.parent.mkdir(parents=True, exist_ok=True)
        self.initialize()

    def connect(self):
        connection = sqlite3.connect(self.path)
        connection.row_factory = sqlite3.Row
        connection.execute("PRAGMA foreign_keys = ON")
        return connection

    def initialize(self):
        with closing(self.connect()) as conn, conn:
            conn.executescript("""
                CREATE TABLE IF NOT EXISTS simulation_runs (
                    id INTEGER PRIMARY KEY,
                    started_at TEXT DEFAULT CURRENT_TIMESTAMP
                );

                CREATE TABLE IF NOT EXISTS sensor_measurements (
                    run_id INTEGER NOT NULL,
                    minute INTEGER NOT NULL,
                    temperature_c REAL NOT NULL,
                    humidity_pct REAL NOT NULL,
                    rainfall_mm REAL NOT NULL,
                    soil_moisture_pct REAL NOT NULL,
                    pump_running INTEGER NOT NULL,
                    water_used_l REAL NOT NULL,

                    PRIMARY KEY (run_id, minute),

                    FOREIGN KEY (run_id)
                        REFERENCES simulation_runs(id)
                );
            """)

    def create_run(self):
        with closing(self.connect()) as conn, conn:
            cursor = conn.execute(
                "INSERT INTO simulation_runs DEFAULT VALUES"
            )
            return cursor.lastrowid

    def save_reading(self, run_id: int, reading: Reading):
        with closing(self.connect()) as conn, conn:
            conn.execute("""
                INSERT INTO sensor_measurements (
                    run_id,
                    minute,
                    temperature_c,
                    humidity_pct,
                    rainfall_mm,
                    soil_moisture_pct,
                    pump_running,
                    water_used_l
                )
                VALUES (?, ?, ?, ?, ?, ?, ?, ?)
            """, (
                run_id,
                reading.minute,
                reading.temperature_c,
                reading.humidity_pct,
                reading.rainfall_mm,
                reading.soil_moisture_pct,
                int(reading.pump_running),
                reading.water_used_l
            ))

    def get_readings(self, run_id: int):
        with closing(self.connect()) as conn:
            rows = conn.execute("""
                SELECT *
                FROM sensor_measurements
                WHERE run_id = ?
                ORDER BY minute
            """, (run_id,)).fetchall()

            return [dict(row) for row in rows]