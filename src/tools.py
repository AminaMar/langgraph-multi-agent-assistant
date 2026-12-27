import math
import statistics
from datetime import datetime
from zoneinfo import ZoneInfo

import requests
from ddgs import DDGS
from langchain_core.tools import tool

HEADERS = {"User-Agent": "LangGraphMultiAgentAssistant/1.0 (educational project)"}


# ───────────────────────── Maths tools ─────────────────────────
@tool
def calculator(expression: str) -> str:
    """Evaluate a math expression, e.g. '2*(3+4)**2' or 'sqrt(16)'."""
    allowed = {k: getattr(math, k) for k in dir(math) if not k.startswith("_")}
    try:
        return str(eval(expression, {"__builtins__": {}}, allowed))
    except Exception as e:
        return f"Calculation error: {e}"


@tool
def convert_units(value: float, from_unit: str, to_unit: str) -> str:
    """Convert a value. Supported units: km, m, cm, mile, kg, g, lb, celsius, fahrenheit."""
    a, b = from_unit.lower(), to_unit.lower()
    if a == "celsius" and b == "fahrenheit":
        return f"{value * 9 / 5 + 32:.2f} °F"
    if a == "fahrenheit" and b == "celsius":
        return f"{(value - 32) * 5 / 9:.2f} °C"
    factors = {"km": 1000, "m": 1, "cm": 0.01, "mile": 1609.344,
               "kg": 1, "g": 0.001, "lb": 0.45359237}
    if a in factors and b in factors:
        return f"{value * factors[a] / factors[b]:.4f} {b}"
    return "Unsupported conversion."


@tool
def describe_numbers(numbers: list[float]) -> str:
    """Return mean, median, min and max of a list of numbers."""
    return (f"mean={statistics.mean(numbers):.2f}, median={statistics.median(numbers):.2f}, "
            f"min={min(numbers)}, max={max(numbers)}")


# ───────────────────────── Info tools ─────────────────────────
@tool
def wikipedia(topic: str) -> str:
    """Look a topic up on Wikipedia and return a summary (e.g. 'Ibn Khaldun', 'LangChain', 'Tlemcen')."""
    error = "no page found"
    for lang in ("fr", "en"):
        try:
            r = requests.get(
                f"https://{lang}.wikipedia.org/w/api.php",
                params={"action": "query", "format": "json", "generator": "search",
                        "gsrsearch": topic, "gsrlimit": 1, "prop": "extracts",
                        "exintro": 1, "explaintext": 1, "redirects": 1},
                headers=HEADERS, timeout=10)
            r.raise_for_status()
            pages = r.json().get("query", {}).get("pages", {})
            if pages:
                page = next(iter(pages.values()))
                return f"{page['title']} ({lang}.wikipedia.org): {page.get('extract', '')[:1500]}"
        except Exception as e:
            error = str(e)[:100]
    return f"No Wikipedia result for '{topic}' ({error})."


@tool
def weather(city: str) -> str:
    """Get the current weather of a city (e.g. 'Tlemcen', 'Paris')."""
    try:
        geo = requests.get("https://geocoding-api.open-meteo.com/v1/search",
                           params={"name": city, "count": 1, "language": "en"}, timeout=10).json()
        if not geo.get("results"):
            return f"City '{city}' not found."
        place = geo["results"][0]
        now = requests.get("https://api.open-meteo.com/v1/forecast",
                           params={"latitude": place["latitude"], "longitude": place["longitude"],
                                   "current": "temperature_2m,wind_speed_10m"}, timeout=10).json()["current"]
        return (f"{place['name']} ({place.get('country', '')}): "
                f"{now['temperature_2m']} °C, wind {now['wind_speed_10m']} km/h")
    except Exception as e:
        return f"Weather error: {str(e)[:100]}"


@tool
def date_time(timezone: str = "Africa/Algiers") -> str:
    """Get the current date and time for a timezone (e.g. 'Europe/Paris', 'America/New_York')."""
    try:
        return datetime.now(ZoneInfo(timezone)).strftime("%A %d %B %Y, %H:%M (%Z)")
    except Exception:
        return "Invalid timezone."


@tool
def web_search(query: str) -> str:
    """Search the web for news, prices, recent events or anything not on Wikipedia."""
    try:
        results = DDGS().text(query, max_results=4)
        if not results:
            return "No results found."
        return "\n\n".join(f"{r['title']}\n{r['body']}\n{r['href']}" for r in results)
    except Exception as e:
        return f"Search error: {str(e)[:100]}"


MATHS_TOOLS = [calculator, convert_units, describe_numbers]
INFO_TOOLS = [wikipedia, weather, date_time, web_search]
