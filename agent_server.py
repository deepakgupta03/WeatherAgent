from flask import Flask, request, jsonify
import requests
import re

app = Flask(__name__)
MCP_TOOL_URL = "http://localhost:8000/tools/weather"

def detect_intent_and_city(query):
    q = query.strip()
    if not re.search(r'\bweather\b', q, re.I):
        return None, None
    m = re.search(r'weather in ([A-Za-z\s\.]+)\??$', q, re.I)
    if m:
        city = m.group(1).strip()
        return "weather", city
    m2 = re.search(r'in ([A-Za-z\s\.]+)', q, re.I)
    if m2:
        return "weather", m2.group(1).strip()
    words = q.split()
    return "weather", words[-1].strip("?.")


@app.route("/query", methods=["POST"])
def handle_query():
    data = request.get_json() or {}
    query = data.get("query")
    if not query:
        return jsonify({"error": "query required"}), 400
    intent, city = detect_intent_and_city(query)
    if intent != "weather" or not city:
        return jsonify({"error": "Could not detect weather intent or city"}), 400
    try:
        resp = requests.post(MCP_TOOL_URL, json={"city": city}, timeout=15)
    except Exception as e:
        return jsonify({"error": "Could not reach MCP tool", "detail": str(e)}), 502
    if resp.status_code != 200:
        return jsonify({"error": "Tool error", "detail": resp.text}), 502
    tool_res = resp.json()
    if not tool_res.get("success"):
        return jsonify({"error": "Tool failure", "detail": tool_res}), 502
    d = tool_res["data"]
    temp = d.get("temperature")
    unit = d.get("temperature_unit")
    desc = d.get("textDescription")
    wind = d.get("windSpeed")
    ts = d.get("timestamp")
    parts = [f"Weather for {d.get('city')}: {desc}."]
    if temp is not None:
        parts.append(f"Temperature: {temp} {unit}.")
    if wind:
        parts.append(f"Wind: {wind}.")
    if ts:
        parts.append(f"As of: {ts}.")
    return jsonify({"response": " ".join(parts), "tool_data": d})


if __name__ == "__main__":
    app.run(port=8001)
