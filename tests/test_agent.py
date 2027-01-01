import io
import json
import unittest

from dataclasses import replace
from unittest.mock import patch

from agrotwin.agent import AgricultureAgent
from agrotwin.simulator import Simulator


class AgentTests(unittest.TestCase):

    def setUp(self):
        self.agent = AgricultureAgent()
        self.reading = Simulator().step(rainfall_mm=0)

    def test_start_irrigation(self):
        reading = replace(
            self.reading,
            soil_moisture_pct=17
        )
        self.assertEqual(
            self.agent.recommend_action(reading), "START"
        )

    def test_stop_irrigation_when_raining(self):
        reading = replace(
            self.reading,
            rainfall_mm=2,
            pump_running=True
        )
        self.assertEqual(
            self.agent.recommend_action(reading), "STOP"
        )

    def test_stop_irrigation_when_soil_is_wet(self):
        reading = replace(
            self.reading,
            soil_moisture_pct=30,
            pump_running=True
        )
        self.assertEqual(
            self.agent.recommend_action(reading), "STOP"
        )

    def test_wait_when_moisture_is_normal(self):
        self.assertEqual(
            self.agent.recommend_action(self.reading), "WAIT"
        )

    def test_continue_irrigation(self):
        reading = replace(
            self.reading,
            soil_moisture_pct=25,
            pump_running=True
        )
        self.assertEqual(
            self.agent.recommend_action(reading), "CONTINUE"
        )

    @patch("agrotwin.agent.urlopen")
    def test_ai_explanation(self, mock_urlopen):
        mock_response = {
            "message": {
                "content": "Irrigation is recommended."
            }
        }

        mock_urlopen.return_value = io.BytesIO(
            json.dumps(mock_response).encode("utf-8")
        )

        reading = replace(
            self.reading,
            soil_moisture_pct=17
        )

        result = self.agent.analyze(reading)

        self.assertEqual(result["action"], "START")
        self.assertEqual(
            result["explanation"],
            "Irrigation is recommended."
        )
        mock_urlopen.assert_called_once()


if __name__ == "__main__":
    unittest.main()