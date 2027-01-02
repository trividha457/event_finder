import os
import csv
from datetime import date, timedelta
import requests
import pandas as pd
from flask import Flask, render_template, request, redirect, url_for, flash
from flask_login import LoginManager, UserMixin, login_user, logout_user, login_required, current_user

app = Flask(__name__)
app.secret_key = "supersecretkey"

# --- Login setup ---
login_manager = LoginManager()
login_manager.init_app(app)
login_manager.login_view = "login"
login_manager.login_message = "Please log in."

users = {}


class User(UserMixin):
    def __init__(self, email, name):
        self.id = email
        self.email = email
        self.name = name


@login_manager.user_loader
def load_user(email):
    if email in users:
        return User(email, users[email]["name"])
    return None


# --- TICKETMASTER API KEY (your Consumer Key) ---
TICKETMASTER_API_KEY = "xJSCfp7EOAhF5ZlZ4xIssMPA8KpX6GYO"  # your key
EVENTS_CSV = os.path.join(os.path.dirname(__file__), "events.csv")
EVENT_FIELDS = [
    "name", "city", "pincode", "category", "date", "time", "venue",
    "organizer", "latitude", "longitude"
]


def ticketmaster_to_df(events_data):
    rows = []
    for e in events_data.get("_embedded", {}).get("events", []):
        name = e.get("name", "No name")
        dates = e.get("dates", {})
        start = dates.get("start", {})
        city = e.get("_embedded", {}).get("venues", [{}])[0].get("city", {}).get("name", "Unknown")
        venue = e.get("_embedded", {}).get("venues", [{}])[0].get("name", "Unknown")
        date = start.get("localDate", "No date")
        time = start.get("localTime", "No time")
        url = e.get("url", "")

        rows.append({
            "name": name,
            "city": city,
            "venue": venue,
            "date": date,
            "time": time,
            "ticket_url": url,
        })
    return pd.DataFrame(rows)


def load_events_from_api(city="", date_filter=""):
    url = "https://app.ticketmaster.com/discovery/v2/events.json"
    params = {
        "apikey": TICKETMASTER_API_KEY,
        "countryCode": "IN",  # ← India only
    }

    if city:
        params["city"] = city

    today = pd.Timestamp.today().date().isoformat()
    if date_filter == "today":
        params["startDateTime"] = today + "T00:00:00Z"
        params["endDateTime"] = today + "T23:59:59Z"
    elif date_filter == "next7days":
        next7 = (pd.Timestamp.today() + pd.Timedelta(days=7)).date().isoformat()
        params["startDateTime"] = today + "T00:00:00Z"
        params["endDateTime"] = next7 + "T23:59:59Z"
    elif date_filter == "next14days":
        next14 = (pd.Timestamp.today() + pd.Timedelta(days=14)).date().isoformat()
        params["startDateTime"] = today + "T00:00:00Z"
        params["endDateTime"] = next14 + "T23:59:59Z"


    try:
        resp = requests.get(url, params=params)
        if resp.status_code == 200:
            data = resp.json()
            return ticketmaster_to_df(data)
    except Exception as e:
        print("Ticketmaster API error:", e)
    return pd.DataFrame(columns=["name", "city", "venue", "date", "time", "ticket_url"])


def load_local_events(city="", date_filter=""):
    events = []
    if not os.path.exists(EVENTS_CSV):
        return events

    with open(EVENTS_CSV, newline="", encoding="utf-8") as csv_file:
        for row in csv.DictReader(csv_file):
            event_date = row.get("date", "")
            if city and row.get("city", "").lower() != city.lower():
                continue
            if date_filter == "today" and event_date != date.today().isoformat():
                continue
            if date_filter in ("next7days", "next14days"):
                try:
                    parsed_date = date.fromisoformat(event_date)
                except ValueError:
                    continue
                days = 7 if date_filter == "next7days" else 14
                if not date.today() <= parsed_date <= date.today() + timedelta(days=days):
                    continue
            events.append({
                "name": row.get("name", "No name"),
                "city": row.get("city", "Unknown"),
                "venue": row.get("venue", "Unknown"),
                "date": event_date,
                "time": row.get("time", "No time"),
                "ticket_url": "",
                "source": "Created",
                "category": row.get("category", ""),
                "organizer": row.get("organizer", ""),
            })
    return events


@app.route("/")
@login_required
def index():
    # default city = Guntur if not set in URL
    city = request.args.get("city", "Guntur").strip()
    date_filter = request.args.get("date_filter", "").strip()

    df = load_events_from_api(city=city, date_filter=date_filter)
    api_events = df.to_dict(orient="records")
    for event in api_events:
        event["source"] = "Ticketmaster"
    local_events = load_local_events(city=city, date_filter=date_filter)

    return render_template(
        "index.html",
        events=local_events + api_events,
        user=current_user
    )


@app.route("/create-event", methods=["GET", "POST"])
@login_required
def create_event():
    if request.method == "POST":
        event = {field: request.form.get(field, "").strip() for field in EVENT_FIELDS}
        required = ["name", "city", "date", "time", "venue", "organizer"]
        missing = [field for field in required if not event[field]]
        if missing:
            flash("Please complete all required event fields.")
            return render_template("create_event.html", event=event)

        file_exists = os.path.exists(EVENTS_CSV)
        with open(EVENTS_CSV, "a", newline="", encoding="utf-8") as csv_file:
            writer = csv.DictWriter(csv_file, fieldnames=EVENT_FIELDS)
            if not file_exists or os.path.getsize(EVENTS_CSV) == 0:
                writer.writeheader()
            writer.writerow(event)

        flash("Event created successfully.")
        return redirect(url_for("index", city=event["city"]))
    return render_template("create_event.html", event={})


@app.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        email = request.form["email"].strip()
        password = request.form["password"]
        user = users.get(email)
        if user and user["password"] == password:
            login_user(User(email, user["name"]))
            return redirect(url_for("index"))
        flash("Invalid email or password.")
    return render_template("login.html")


@app.route("/signup", methods=["GET", "POST"])
def signup():
    if request.method == "POST":
        name = request.form["name"].strip()
        email = request.form["email"].strip()
        password = request.form["password"]
        confirm = request.form["confirm_password"]
        if password != confirm:
            flash("Passwords do not match.")
            return render_template("signup.html")
        if email in users:
            flash("Email already exists.")
            return render_template("signup.html")
        users[email] = {"name": name, "password": password}
        flash("Account created successfully.")
        return redirect(url_for("login"))
    return render_template("signup.html")


@app.route("/logout")
@login_required
def logout():
    logout_user()
    return redirect(url_for("login"))


if __name__ == "__main__":
    app.run(debug=True, host="127.0.0.1", port=5000)