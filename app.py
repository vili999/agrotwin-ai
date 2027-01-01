import os
from agrotwin.database import Database, DEFAULT_DB_PATH

from dataclasses import asdict
from datetime import datetime, date, time, timedelta
from time import monotonic
from agrotwin.agent import AgricultureAgent
from agrotwin.simulator import Reading
from agrotwin.tool_agent import ToolAgent

import streamlit as st

from agrotwin.simulator import Simulator

st.set_page_config(
    page_title="AgroTwin AI",
    page_icon="🌱",
    layout="wide"
)

# Initialize simulation state
def reset_simulation():
    st.session_state.database = Database(
        os.getenv("AGROTWIN_DB_PATH", str(DEFAULT_DB_PATH))
    )

    st.session_state.run_id = (
        st.session_state.database.create_run()
    )

    st.session_state.simulator = Simulator()
    st.session_state.history = []
    st.session_state.running = False
    st.session_state.last_tick = monotonic()
    st.session_state.start_date = datetime.combine(
        date.today(), time(8, 0)
    )
    st.session_state.ai_recommendation = None
    st.session_state.agent_chat = []

if "running" not in st.session_state:
    reset_simulation()


def advance_simulation():
    reading = st.session_state.simulator.step()

    st.session_state.database.save_reading(
        st.session_state.run_id,
        reading
    )

    st.session_state.history.append(asdict(reading))

    st.session_state.history = (
        st.session_state.history[-500:]
    )


sim = st.session_state.simulator

st.title("🌱 AgroTwin AI")
st.caption("Smart Agriculture | Digital Twin Simulation")

# Simulation controls
st.sidebar.header("Simulation controls")

speed = st.sidebar.selectbox(
    "Measurement interval",
    options=[1, 2, 5, 10, 30],
    index=2,
    format_func=lambda value: f"{value} seconds"
)

if st.sidebar.button(
    "Pause simulation" if st.session_state.running
    else "Start simulation"
):
    st.session_state.running = not st.session_state.running
    st.session_state.last_tick = monotonic()

if st.sidebar.button(
    "Advance 15 minutes",
    disabled=st.session_state.running
):
    advance_simulation()

if st.sidebar.button("Reset simulation"):
    reset_simulation()
    st.rerun()

# Irrigation device controls
st.sidebar.header("Device controls")

if st.sidebar.button("Start pump"):
    sim.start_pump()

if st.sidebar.button("Stop pump"):
    sim.stop_pump()

def render_ai_assistant(sim, history):
    st.subheader("🤖 AI Irrigation Assistant")
    st.caption("Local AI model: Qwen3 4B")

    if st.button("Analyze current conditions"):
        st.session_state.ai_recommendation = None

        latest = {
            **history[-1],
            "pump_running": sim.pump_running
        }

        reading = Reading(**latest)

        try:
            with st.spinner("AI is analyzing sensor data..."):
                agent = AgricultureAgent()
                result = agent.analyze(reading)

                st.session_state.ai_recommendation = {
                    **result,
                    "minute": reading.minute
                }

        except (OSError, ValueError, KeyError, TypeError):
            st.error(
                "AI analysis failed. "
                "Check whether Ollama is running."
            )

    result = st.session_state.get("ai_recommendation")

    if result:
        action = result["action"]

        if action == "START":
            st.success("Recommendation: START irrigation")

        elif action == "STOP":
            st.warning("Recommendation: STOP irrigation")

        elif action == "CONTINUE":
            st.info("Recommendation: CONTINUE irrigation")

        else:
            st.info("Recommendation: WAIT")

        st.markdown(result["explanation"])

        st.caption(
            f"Analysis at simulation minute {result['minute']}. "
            "No automatic device activation."
        )

def render_agent_chat(sim, history):
    st.subheader("💬 AgroTwin AI Chat")
    st.caption("Ask questions about your simulated field.")

    if "agent_chat" not in st.session_state:
        st.session_state.agent_chat = []

    transcript = st.container()

    with st.form("agent_chat_form", clear_on_submit=True):
        question = st.text_input(
            "Your question",
            placeholder="Should I irrigate now?"
        )
        submitted = st.form_submit_button("Send")

    if submitted and question.strip():
        reading = Reading(**{
            **history[-1],
            "pump_running": sim.pump_running
        })

        try:
            with st.spinner("Agent is analyzing your question..."):
                result = ToolAgent().ask(question, reading)

                st.session_state.agent_chat.append({
                    "question": question,
                    "answer": result["answer"],
                    "tools": result["tools_used"],
                    "minute": reading.minute
                })

                st.session_state.agent_chat = (
                    st.session_state.agent_chat[-20:]
                )

        except (OSError, ValueError, KeyError, TypeError) as error:
            st.error(f"Agent request failed: {error}")

    with transcript:
        for item in st.session_state.agent_chat:

            with st.chat_message("user"):
                st.write(item["question"])

            with st.chat_message("assistant"):
                st.markdown(item["answer"])

                st.caption(
                    "Tools used: " + ", ".join(item["tools"])
                )

                st.caption(
                    f"Simulation minute: {item['minute']}"
                )

# Live dashboard
@st.fragment(
    run_every=speed if st.session_state.running else None
)
def dashboard():

    if st.session_state.running:
        now = monotonic()

        if now - st.session_state.last_tick >= speed:
            advance_simulation()
            st.session_state.last_tick = now

    sim = st.session_state.simulator
    history = st.session_state.history

    simulated_time = (
        st.session_state.start_date
        + timedelta(minutes=sim.minute)
    )

    st.caption(
        f"Simulated time: {simulated_time:%d.%m.%Y %H:%M}"
    )

    if st.session_state.running:
        st.success("Simulation running")
    else:
        st.info("Simulation paused")

    col1, col2, col3 = st.columns(3)

    col1.metric("Soil moisture", f"{sim.soil_moisture_pct:.2f}%")
    col2.metric("Irrigation pump", "ON" if sim.pump_running else "OFF")
    col3.metric("Water consumption", f"{sim.water_used_l:.0f} L")

    if history:
        latest = history[-1]

        col4, col5, col6 = st.columns(3)

        col4.metric("Air temperature", f"{latest['temperature_c']} °C")
        col5.metric("Air humidity", f"{latest['humidity_pct']}%")
        col6.metric("Rainfall", f"{latest['rainfall_mm']} mm")

        render_ai_assistant(sim, history)
        render_agent_chat(sim, history)

        st.subheader("Soil moisture")
        st.line_chart(history, x="minute", y="soil_moisture_pct")

        st.subheader("Temperature")
        st.line_chart(history, x="minute", y="temperature_c")

        st.subheader("Sensor measurements")
        st.dataframe(list(reversed(history)))

    else:
        st.info("Start the simulation to generate measurements.")


dashboard()