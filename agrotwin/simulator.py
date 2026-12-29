"""A deterministic, synthetic weather, soil, and irrigation simulator.

This is a demo model, not an agronomic model or a hardware controller.
"""
from dataclasses import dataclass
from math import sin, tau
from random import Random


@dataclass(frozen=True)
class Reading:
    minute: int
    temperature_c: float
    humidity_pct: float
    rainfall_mm: float
    soil_moisture_pct: float
    pump_running: bool
    water_used_l: float


class Simulator:
    STEP_MINUTES = 15
    MAX_PUMP_MINUTES = 60
    FLOW_L_PER_MINUTE = 10.0

    def __init__(self, seed: int = 42, soil_moisture_pct: float = 25.0):
        if not 0 <= soil_moisture_pct <= 100:
            raise ValueError("Soil moisture must be between 0 and 100")
        self._random = Random(seed)
        self.minute = 0
        self.soil_moisture_pct = soil_moisture_pct
        self.pump_running = False
        self.pump_minutes = 0
        self.water_used_l = 0.0

    def start_pump(self) -> None:
        """Start the virtual pump; repeated requests do not reset its timer."""
        if not self.pump_running:
            self.pump_running = True
            self.pump_minutes = 0

    def stop_pump(self) -> None:
        self.pump_running = False
        self.pump_minutes = 0

    def step(self, rainfall_mm: float | None = None) -> Reading:
        """Advance 15 simulated minutes and return a telemetry snapshot."""
        if rainfall_mm is not None and not 0 <= rainfall_mm <= 100:
            raise ValueError("Rainfall must be between 0 and 100 mm per step")
        self.minute += self.STEP_MINUTES
        hour = (8 + self.minute / 60) % 24
        temperature = 24 + 7 * sin(tau * (hour - 8) / 24) + self._random.uniform(-0.4, 0.4)
        humidity = max(0, min(100, 65 - (temperature - 20) * 2))
        rain = rainfall_mm if rainfall_mm is not None else (self._random.uniform(0.2, 1.0) if self._random.random() < 0.05 else 0.0)
        evaporation = max(0, temperature - 10) * 0.012
        irrigation = 0.0
        if self.pump_running:
            self.pump_minutes += self.STEP_MINUTES
            self.water_used_l += self.FLOW_L_PER_MINUTE * self.STEP_MINUTES
            irrigation = 1.3
            if self.pump_minutes >= self.MAX_PUMP_MINUTES:
                self.stop_pump()
        self.soil_moisture_pct = max(0, min(100, self.soil_moisture_pct + rain * 0.8 + irrigation - evaporation))
        return Reading(self.minute, round(temperature, 2), round(humidity, 2), round(rain, 2), round(self.soil_moisture_pct, 2), self.pump_running, self.water_used_l)
