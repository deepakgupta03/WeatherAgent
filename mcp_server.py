from flask import Flask, request, jsonify
import requests

app = Flask(__name__)

USER_AGENT = "AgenticAI/1.0 (example@example.com)"

def geocode(city):
    url = "https://nominatim.openstreetmap.org/search"
    params = {"q": city, "format": "json", "limit": 1}
    headers = {"User-Agent": USER_AGENT}
    r = requests.get(url, params=params, headers=headers, timeout=10)
    r.raise_for_status()
    data = r.json()
    if not data:
        raise ValueError(f"Could not geocode city: {city}")
    return float(data[0]["lat"]), float(data[0]["lon"])


@app.route("/tools/weather", methods=["POST"])
def weather_tool():
    data = request.get_json() or {}
    city = data.get("city")
    if not city:
        return jsonify({"error": "city parameter required"}), 400
    try:
        lat, lon = geocode(city)
        headers = {"User-Agent": USER_AGENT, "Accept": "application/ld+json"}
        obs_latest_url = f"https://api.weather.gov/points/{lat},{lon}/observations/latest"
        r2 = requests.get(obs_latest_url, headers=headers, timeout=10)
        r2.raise_for_status()
        obs = r2.json()
        props = obs.get("properties", {})
        result = {
            "city": city,
            "timestamp": props.get("timestamp"),
            "textDescription": props.get("textDescription"),
            "temperature": None,
            "temperature_unit": None,
            "windSpeed": props.get("windSpeed"),
            "relativeHumidity": props.get("relativeHumidity"),
        }
        temp = props.get("temperature")
        if temp and temp.get("value") is not None:
            # temperature value is in Celsius by default
            result["temperature"] = round(temp.get("value", 0), 1)
            result["temperature_unit"] = temp.get("unitCode")
        return jsonify({"success": True, "data": result})
    except Exception as e:
        return jsonify({"error": str(e)}), 500


if __name__ == "__main__":
    app.run(port=8000)
