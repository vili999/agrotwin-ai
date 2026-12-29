import unittest
from agrotwin.simulator import Simulator


class SimulatorTests(unittest.TestCase):
    def test_seed_reproducibility(self):
        a, b = Simulator(seed=7), Simulator(seed=7)
        self.assertEqual([a.step() for _ in range(10)], [b.step() for _ in range(10)])

    def test_dry_soil_loses_moisture(self):
        s = Simulator()
        self.assertLess(s.step(rainfall_mm=0).soil_moisture_pct, 25)

    def test_rain_increases_moisture(self):
        s = Simulator()
        self.assertGreater(s.step(rainfall_mm=3).soil_moisture_pct, 25)

    def test_virtual_pump_increases_moisture_and_uses_water(self):
        s = Simulator()
        s.start_pump()
        reading = s.step(rainfall_mm=0)
        self.assertGreater(reading.soil_moisture_pct, 25)
        self.assertEqual(reading.water_used_l, 150)
        self.assertTrue(reading.pump_running)

    def test_pump_times_out_even_with_repeated_start(self):
        s = Simulator()
        for _ in range(4):
            s.start_pump()
            reading = s.step(rainfall_mm=0)
        self.assertFalse(reading.pump_running)
        self.assertEqual(s.step(rainfall_mm=0).water_used_l, 600)

    def test_moisture_bounded(self):
        s = Simulator(soil_moisture_pct=99)
        self.assertEqual(s.step(rainfall_mm=50).soil_moisture_pct, 100)

    def test_manual_stop(self):
        s = Simulator()
        s.start_pump()
        s.stop_pump()
        self.assertEqual(s.step(rainfall_mm=0).water_used_l, 0)


if __name__ == '__main__':
    unittest.main()
