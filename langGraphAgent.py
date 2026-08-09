import os
from typing import TypedDict

import requests

from transaction_db import format_transaction_response


class AgentState(TypedDict):
    input: str
    intent: str
    location: str
    response: str


def classify_intent(state: AgentState):
    text = state["input"].lower()

    if any(keyword in text for keyword in ["transaction", "transactions", "transfer", "payment", "amount", "from", "to"]):
        state["intent"] = "transactions"
    elif any(keyword in text for keyword in ["weather", "forecast", "temperature", "rain", "sunny"]):
        state["intent"] = "weather"
    else:
        state["intent"] = "general"

    return state


def extract_location(state: AgentState):
    text = state["input"].strip()
    if " in " in text.lower():
        city = text.split(" in ", 1)[1].split()[0]
    else:
        words = text.split()
        city = words[-1] if words else ""
    state["location"] = city.strip("?.,")
    return state


def weather_tool(state: AgentState):
    city = state["location"]
    if not city:
        state["response"] = "I need a city name to check the weather."
        return state

    try:
        geo_url = f"https://geocoding-api.open-meteo.com/v1/search?name={city}"
        geo_data = requests.get(geo_url, timeout=10).json()
        if "results" not in geo_data or not geo_data["results"]:
            state["response"] = f"I couldn’t find weather data for {city}."
            return state

        lat = geo_data["results"][0]["latitude"]
        lon = geo_data["results"][0]["longitude"]

        weather_url = (
            f"https://api.open-meteo.com/v1/forecast?"
            f"latitude={lat}&longitude={lon}&current_weather=true"
        )
        weather_data = requests.get(weather_url, timeout=10).json()
        temp = weather_data["current_weather"]["temperature"]
        wind = weather_data["current_weather"]["windspeed"]
        state["response"] = (
            f"Current weather in {city}: {temp}°C, Wind Speed: {wind} km/h"
        )
    except Exception:
        state["response"] = f"I couldn’t fetch the weather for {city} right now."

    return state


def handle_transactions(state: AgentState):
    state["response"] = format_transaction_response(state["input"])
    return state


def handle_general(state: AgentState):
    try:
        from groq import Groq

        api_key = os.getenv("GROQ_API_KEY")
        if not api_key:
            raise RuntimeError("No Groq API key")

        client = Groq(api_key=api_key)
        chat_completion = client.chat.completions.create(
            messages=[{"role": "user", "content": state["input"]}],
            model="llama-3.3-70b-versatile",
        )
        state["response"] = chat_completion.choices[0].message.content
    except Exception:
        state["response"] = (
            "I can help with general questions. For transaction lookups, ask things like "
            "'Show me transaction 1002' or 'Show transactions from Alice'."
        )
    return state


def multiAgentAgent(user_input: str):
    state: AgentState = {
        "input": user_input,
        "intent": "",
        "location": "",
        "response": "",
    }

    state = classify_intent(state)

    if state["intent"] == "transactions":
        state = handle_transactions(state)
    elif state["intent"] == "weather":
        state = extract_location(state)
        state = weather_tool(state)
    else:
        state = handle_general(state)

    return state["response"]


