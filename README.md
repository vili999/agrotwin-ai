# AgroTwin AI

A local-first, agentic AI experiment for simulated precision agriculture. No company code, real farm data, or physical hardware is required.

## Milestone 1 — simulation foundation

- Synthetic weather telemetry: temperature, humidity and rainfall.
- Soil moisture responds to rain, evaporation and simulated irrigation.
- Virtual irrigation pump with manual start/stop, water-use tracking and an automatic session timeout.
- Repeatable simulation and automated unit tests.

The simulation is intentionally simplified and not calibrated for real agriculture. The pump is virtual, and the reported status is the state at the end of each step. No real equipment is controlled. No AI model is connected yet.

## Run locally

Requires Python 3.10+ (CI uses 3.12). No third-party packages are needed for this milestone.

From the project directory:

```powershell
python -m agrotwin
python -m agrotwin --pump-on --steps 8
python -m unittest discover -s tests -v
```

If Windows uses the Python launcher instead, replace `python` with `py`.

## Roadmap

1. Weather, soil and pump simulators (this milestone).
2. Simple Streamlit dashboard and SQLite telemetry storage.
3. Local LLM via Ollama and a typed agent framework; validated tools for virtual device control.
4. Synthetic crop protection and fertiliser records with informational tools only.
5. Docker, CI checks, documentation and a public demo.

## Publishing

Create a new, empty GitHub repository named `agrotwin-ai` (or choose another name if unavailable). In this directory:

```powershell
git init -b main
git add .
git commit -m "Initialize simulator and tests"
git remote add origin https://github.com/YOUR_USERNAME/agrotwin-ai.git
git push -u origin main
```

A small GitHub Actions workflow runs tests on push and pull requests. Choose the repository's licence before publishing under an open-source licence.
