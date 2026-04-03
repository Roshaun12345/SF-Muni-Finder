from flask import Flask, request, render_template, url_for, flash, redirect, jsonify
import requests
import json
from datetime import datetime
import pytz
import os
from dotenv import load_dotenv

load_dotenv()

# Initialize Flask app
app = Flask(__name__)
app.config['SECRET_KEY'] = os.getenv('SECRET_KEY')

# API key and endpoint configurations
api_key = os.getenv('API_KEY')
agency = "SF"

# Endpoint URL for fetching stops
url_stops = f'http://api.511.org/transit/stops?api_key={api_key}&operator_id={agency}'

# Cache stops at startup so we don't re-fetch on every request
_stops_cache = []
_stop_ids_cache = set()

# Stop class to store stop details
class Stop:
    def __init__(self, stop_id, name, latitude, longitude):
        self.stop_id = stop_id
        self.name = name
        self.latitude = latitude
        self.longitude = longitude

# Bus class to store bus details
class Bus:
    def __init__(self, line, direction, lineName, stoppoint, wait, directionn):
        self.line = line
        self.lineName = lineName
        self.direction = direction
        self.stoppoint = stoppoint
        self.wait = wait
        self.directionn = directionn

# Function to fetch and parse stop details from API
def get_stops():
    global _stops_cache, _stop_ids_cache
    if _stops_cache:
        return _stops_cache

    places = []
    response = requests.get(url_stops)
    if response.status_code == 200:
        try:
            data = response.content.decode('utf-8-sig')
            json_data = json.loads(data)
            stopss = json_data['Contents']['dataObjects']['ScheduledStopPoint']

            for stop in stopss:
                stop_id = stop.get("id", "N/A")
                name = stop.get("Name", "N/A")
                location = stop.get("Location", {})
                longitude = location.get("Longitude", "N/A")
                latitude = location.get("Latitude", "N/A")

                stop_object = Stop(stop_id, name, latitude, longitude)
                places.append(stop_object)

            _stops_cache = places
            _stop_ids_cache = {s.stop_id for s in places}

        except ValueError as e:
            print("Error parsing JSON:", e)
    else:
        print(f"Error: {response.status_code}")
        print(response.text)
    return places

# Function to fetch bus details at a specific stop
def get_list(stop_id):
    url_monitor = f'http://api.511.org/transit/StopMonitoring?api_key={api_key}&stopcode={stop_id}&agency={agency}&format=json'
    response = requests.get(url_monitor)
    vehicles = []
    if response.status_code == 200:
        try:
            data = response.content.decode('utf-8-sig')
            json_data = json.loads(data)
            monitored_stop_visits = json_data['ServiceDelivery']['StopMonitoringDelivery']['MonitoredStopVisit']

            for visit in monitored_stop_visits:
                stoppoint = visit['MonitoredVehicleJourney']['MonitoredCall']['StopPointRef']

                if stoppoint == stop_id:
                    line = visit['MonitoredVehicleJourney']['LineRef']
                    directionref = visit['MonitoredVehicleJourney']['DirectionRef']
                    directionref = "Inbound" if directionref == "IB" else "Outbound" if directionref == "OB" else directionref

                    linename = visit['MonitoredVehicleJourney']['PublishedLineName']
                    departure_time = visit['MonitoredVehicleJourney']['MonitoredCall']['AimedDepartureTime']
                    destination = visit['MonitoredVehicleJourney']['MonitoredCall']['DestinationDisplay']

                    utc_time = datetime.fromisoformat(departure_time.replace("Z", "+00:00"))
                    sf_zone = pytz.timezone("America/Los_Angeles")
                    sf_time = utc_time.astimezone(sf_zone)
                    current_time = datetime.now(sf_zone)
                    sf_time_formatted = sf_time.strftime("%I:%M %p")

                    wait_time = sf_time - current_time
                    if wait_time.total_seconds() < 0:
                        wait_time = -1
                    else:
                        wait_time = int(wait_time.total_seconds() // 60)

                    bus_object = Bus(line, directionref, linename, sf_time_formatted, wait_time, destination)
                    vehicles.append(bus_object)

        except ValueError as e:
            print("Error parsing JSON:", e)
    else:
        print(f"Error: {response.status_code}")
        print(response.text)
    return vehicles

# Route to display home page
@app.route("/")
@app.route("/home", methods=["GET", "POST"])
def home():
    return render_template('mainpage.html')

# Route to display bus times for a specific stop
@app.route("/time")
def time():
    stop_id = request.args.get("stop_id", "").strip()
    if not stop_id:
        flash("No stop ID provided.", "danger")
        return redirect(url_for("home"))
    Curr_buses = get_list(stop_id)
    return render_template('time.html', buses=Curr_buses, stop=stop_id)

# AJAX endpoint to refresh bus data without full page reload
@app.route("/buses")
def buses():
    stop_id = request.args.get("stop_id", "").strip()
    if not stop_id:
        return jsonify([])
    Curr_buses = get_list(stop_id)
    return jsonify([{
        "line": b.line,
        "lineName": b.lineName,
        "direction": b.direction,
        "directionn": b.directionn,
        "wait": b.wait,
        "stoppoint": b.stoppoint,
    } for b in Curr_buses])

# AJAX endpoint to search stops by name
@app.route("/search")
def search():
    query = request.args.get("q", "").strip().lower()
    if not query:
        return jsonify([])
    get_stops()  # ensure cache is populated
    results = [
        {"id": s.stop_id, "name": s.name}
        for s in _stops_cache
        if query in s.name.lower()
    ][:20]
    return jsonify(results)

# Route to display all stops
@app.route("/ids")
def idss():
    placess = get_stops()
    return render_template('stops.html', place=placess)

# Run the Flask application
if __name__ == "__main__":
    app.run(debug=True)
