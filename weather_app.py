import json
import urllib.parse
import urllib.request
import streamlit as st

def fetch_json(url):
    req = urllib.request.Request(
        url,
        headers={"User-Agent": "Mozilla/5.0 (WeatherActivityPlanner/1.0)"},
    )
    with urllib.request.urlopen(req, timeout=10) as response:
        return json.loads(response.read().decode("utf-8"))

def fetch_weather(city_name):
    cleaned_city = city_name.strip()
    if cleaned_city.lower() == "abudhabi":
        cleaned_city = "Abu Dhabi"

    encoded_city = urllib.parse.quote(cleaned_city)
    geo_host = "geocoding-api." + "open-meteo.com"
    geo_url = f"https://{geo_host}/v1/search?name={encoded_city}&count=1&language=en&format=json"

    geo_data = fetch_json(geo_url)

    if "results" not in geo_data or not geo_data["results"]:
        return None

    location = geo_data["results"][0]
    lat, lon = location["latitude"], location["longitude"]
    resolved_name = (
        f"{location['name']}, {location.get('country', '')}".strip(", ")
    )

    api_host = "api." + "open-meteo.com"
    weather_url = (
        f"https://{api_host}/v1/forecast?"
        f"latitude={lat}&longitude={lon}&current=temperature_2m,precipitation,wind_speed_10m,uv_index"
    )

    weather_data = fetch_json(weather_url)
    current = weather_data["current"]
    return {
        "city": resolved_name,
        "temp": current["temperature_2m"],
        "precip": current["precipitation"],
        "wind": current["wind_speed_10m"],
        "uv": current["uv_index"],
    }

def recommend_activities(temp, precip, wind, uv):
    suggestions = []

    if precip > 0.5:
        return [
            "Visit a museum, art gallery, or indoor shopping mall",
            "Watch a movie or read at a cozy café",
            "Do an indoor workout or try a new cooking recipe",
        ]

    # New rule: UV > 6 and Temperature > 29°C
    if uv > 6 and temp > 29:
        suggestions.append(
            "Go swimming (high UV and warm weather—don't forget sunscreen!)"
        )

    if temp >= 32:
        if uv <= 6:
            suggestions.append("Go swimming or visit an indoor air-conditioned venue")
        else:
            suggestions.append("Visit an indoor air-conditioned venue during peak sun")
        suggestions.append("Wait until evening for a waterfront walk")
    elif 20 <= temp < 32:
        suggestions.append("Go for a hike, jog, or bike ride in the park")
        suggestions.append("Have a picnic or dine outdoors")
        if wind > 20:
            suggestions.append("Great breeze for flying a kite or sailing")
    elif 10 <= temp < 20:
        suggestions.append("Take a brisk walk or go sightseeing on foot")
        suggestions.append("Visit an outdoor market or botanical garden")
    else:
        suggestions.append("Bundle up for a short winter walk")
        suggestions.append("Visit an indoor climbing gym, library, or bowling alley")

    return suggestions

st.set_page_config(page_title="Weather Activity Planner", page_icon="🌤️")
st.title("🌤️ Weather Activity Planner")
st.write("Enter a city to check live conditions and get activity ideas.")

city_input = st.text_input(
    "City Name", placeholder="e.g., Abu Dhabi, Wollongong, Tokyo"
)

if st.button("Get Activities", type="primary"):
    if not city_input.strip():
        st.warning("Please enter a city name first.")
    else:
        try:
            with st.spinner("Checking weather..."):
                data = fetch_weather(city_input)
            if not data:
                st.error(
                    f"Could not find '{city_input}'. Try checking the spelling."
                )
            else:
                st.subheader(f"Current Weather in {data['city']}")
                col1, col2, col3, col4 = st.columns(4)
                col1.metric("Temperature", f"{data['temp']} °C")
                col2.metric("UV Index", f"{data['uv']}")
                col3.metric("Precipitation", f"{data['precip']} mm")
                col4.metric("Wind Speed", f"{data['wind']} km/h")

                st.subheader("Suggested Activities")
                for item in recommend_activities(
                    data["temp"], data["precip"], data["wind"], data["uv"]
                ):
                    st.success(f"• {item}")
        except Exception as e:
            st.error(f"Error fetching data: {e}")
