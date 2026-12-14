#!/usr/bin/env python3
"""Fetch the next few days' forecast for the inner south and save data/weather.json.

Uses Open-Meteo (free, no key). The page shows it in the "Next few days" planner and
the nightly run gives it to Claude so picks suit the weather. Suburb-level only.
"""

from __future__ import annotations

import json
import sys
from pathlib import Path
from urllib.parse import urlencode
from urllib.request import urlopen

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "data" / "weather.json"
# Alexandria, at suburb level.
LATITUDE, LONGITUDE = -33.905, 151.195
DAYS = 4

# WMO weather codes, grouped.
CONDITIONS = [
    ({0}, "Clear"),
    ({1}, "Mostly sunny"),
    ({2}, "Partly cloudy"),
    ({3}, "Cloudy"),
    ({45, 48}, "Fog"),
    (set(range(51, 58)), "Drizzle"),
    (set(range(61, 68)), "Rain"),
    (set(range(71, 78)), "Snow"),
    ({80, 81, 82}, "Showers"),
    ({85, 86}, "Snow showers"),
    ({95, 96, 99}, "Storms"),
]


def describe(code: int, high: float, rain_chance: int | None) -> str:
    condition = next((label for codes, label in CONDITIONS if code in codes), "Mixed")
    parts = [condition, f"{round(high)}°"]
    if rain_chance is not None and rain_chance >= 20:
        parts.append(f"{rain_chance}% chance of rain")
    return ", ".join(parts)


def summarise(daily: dict) -> dict[str, str]:
    return {
        day: describe(code, high, rain)
        for day, code, high, rain in zip(
            daily["time"],
            daily["weather_code"],
            daily["temperature_2m_max"],
            daily.get("precipitation_probability_max") or [None] * len(daily["time"]),
        )
    }


def main() -> int:
    query = urlencode({
        "latitude": LATITUDE,
        "longitude": LONGITUDE,
        "daily": "weather_code,temperature_2m_max,precipitation_probability_max",
        "timezone": "Australia/Sydney",
        "forecast_days": DAYS,
    })
    try:
        with urlopen(f"https://api.open-meteo.com/v1/forecast?{query}", timeout=30) as resp:
            daily = json.load(resp)["daily"]
        forecast = summarise(daily)
    except Exception as exc:  # The page works without a forecast.
        print(f"Forecast unavailable: {exc}", file=sys.stderr)
        return 1
    OUT.write_text(json.dumps(forecast, indent=2) + "\n", encoding="utf-8")
    print(f"Forecast saved for {len(forecast)} days")
    return 0


if __name__ == "__main__":
    sys.exit(main())
