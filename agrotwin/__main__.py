"""Run the simulator from the command line."""
import argparse
from .simulator import Simulator


def main() -> None:
    parser = argparse.ArgumentParser(description="AgroTwin AI synthetic telemetry simulator")
    parser.add_argument("--steps", type=int, default=8, help="Number of 15-minute simulation steps")
    parser.add_argument("--seed", type=int, default=42)
    parser.add_argument("--pump-on", action="store_true", help="Start the virtual irrigation pump")
    args = parser.parse_args()
    if args.steps < 1:
        parser.error("--steps must be positive")
    simulator = Simulator(seed=args.seed)
    if args.pump_on:
        simulator.start_pump()
    print("Minute | Temp C | RH %  | Rain mm | Soil % | Pump | Water L")
    for _ in range(args.steps):
        r = simulator.step()
        print(f"{r.minute:6} | {r.temperature_c:6.2f} | {r.humidity_pct:5.1f} | {r.rainfall_mm:7.2f} | {r.soil_moisture_pct:6.2f} | {'ON ' if r.pump_running else 'OFF'}  | {r.water_used_l:7.1f}")


if __name__ == "__main__":
    main()
