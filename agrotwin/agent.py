import json

from dataclasses import asdict
from urllib.request import Request, urlopen

from agrotwin.simulator import Reading


class AgricultureAgent:

    def __init__(self, model="qwen3:4b"):
        self.model = model
        self.url = "http://localhost:11434/api/chat"

    def recommend_action(self, reading: Reading):
        if reading.rainfall_mm > 0:
            return "STOP" if reading.pump_running else "WAIT"

        if reading.soil_moisture_pct >= 30:
            return "STOP" if reading.pump_running else "WAIT"

        if reading.soil_moisture_pct < 20:
            return "CONTINUE" if reading.pump_running else "START"

        return "CONTINUE" if reading.pump_running else "WAIT"

    def analyze(self, reading: Reading):
        action = self.recommend_action(reading)

        payload = {
            "model": self.model,
            "stream": False,
            "think": False,
            "messages": [
                {
                    "role": "system",
                    "content": (
                        "You are AgroTwin AI, a simulated "
                        "agriculture assistant. Explain the "
                        "provided irrigation decision using "
                        "only the supplied sensor data. "
                        "The simulation starts irrigation below "
                        "20% soil moisture and stops at 30% "
                        "or when rainfall is detected. "
                        "Do not invent facts or statistics. "
                        "Answer in no more than three sentences. "
                        "Do not change the supplied decision."
                        "Never claim that a device has already been activated. "
                    )
                },
                {
                    "role": "user",
                    "content": json.dumps({
                        "sensor_data": asdict(reading),
                        "recommended_action": action
                    })
                }
            ]
        }

        request = Request(
            self.url,
            data=json.dumps(payload).encode("utf-8"),
            headers={"Content-Type": "application/json"},
            method="POST"
        )

        with urlopen(request, timeout=120) as response:
            result = json.load(response)

        content = result["message"]["content"]
        content = content.rsplit("</think>", 1)[-1].strip()

        return {
            "action": action,
            "explanation": content
        }