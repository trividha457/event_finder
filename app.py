import os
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
        next7 = (pd.Timestamp.next7days() + pd.Timedelta(days=7)).date().isoformat()
        params["startDateTime"] = today + "T00:00:00Z"
        params["endDateTime"] = next7 + "T23:59:59Z"


    try:
        resp = requests.get(url, params=params)
        if resp.status_code == 200:
            data = resp.json()
            return ticketmaster_to_df(data)
    except Exception as e:
        print("Ticketmaster API error:", e)
    return pd.DataFrame(columns=["name", "city", "venue", "date", "time", "ticket_url"])


@app.route("/")
@login_required
def index():
    # default city = Guntur if not set in URL
    city = request.args.get("city", "Guntur").strip()
    date_filter = request.args.get("date_filter", "").strip()

    df = load_events_from_api(city=city, date_filter=date_filter)

    return render_template(
        "index.html",
        events=df.to_dict(orient="records"),
        user=current_user
    )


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