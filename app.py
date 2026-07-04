from flask import Flask, render_template, request, redirect, send_file
from scheduler import generate_schedule
from datetime import datetime
from openpyxl import Workbook
import json
import os
import uuid 
import locale



app = Flask(__name__)

DATA_FILE = "data.json"


# ----------------------------
# Load / Save
# ----------------------------

def load_data():
    if not os.path.exists(DATA_FILE):
        return {"doctors": [], "schedule": []}

    with open(DATA_FILE, "r", encoding="utf-8") as f:
        return json.load(f)


def save_data(data):
    with open(DATA_FILE, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=4)


# ----------------------------
# Home Page
# ----------------------------

@app.route("/")
def home():
    data = load_data()
    return render_template("index.html", data=data)


# ----------------------------
# Add Doctor
# ----------------------------
@app.route("/add_doctor", methods=["POST"])
def add_doctor():
    data = load_data()

    name = request.form["name"]
    role = request.form["role"]

    data["doctors"].append({
        "id": str(uuid.uuid4())[:8],
        "name": name,
        "role": role,
        "vacations": [],
        "assigned": 0,
        "last_shift": None
    })

    save_data(data)
    return redirect("/")
# ----------------------------
# Add Vacation (FIXED)
# ----------------------------

@app.route("/add_vacation", methods=["POST"])
def add_vacation():
    data = load_data()

    doctor_id = request.form["doctor_id"]
    start = request.form["start"]
    end = request.form["end"]

    for d in data["doctors"]:
        if d["id"] == doctor_id:
            d["vacations"].append({
                "start": start,
                "end": end
            })
            break

    save_data(data)
    return redirect("/")

# ----------------------------
# DELETE DOCTOR
# ----------------------------

@app.route("/delete/<doc_id>")
def delete(doc_id):
    data = load_data()

    data["doctors"] = [
        d for d in data["doctors"]
       if d["id"] != doc_id
    ]

    save_data(data)
    return redirect("/")


# ----------------------------
# GENERATE SCHEDULE (FIXED)
# ----------------------------

@app.route("/generate", methods=["POST"])
def generate():
    data = load_data()

    start_date = request.form["start"]
    days = int(request.form["days"])

    schedule = generate_schedule(
        data["doctors"],
        start_date,
        days
    )

    data["schedule"] = schedule
    save_data(data)

    return redirect("/")

@app.route("/clear")
def clear():
    data = load_data()
    data["schedule"] = []
    save_data(data)
    return redirect("/")
# ----------------------------
# EXPORT EXCEL (WITH ROLE FIX)
# ----------------------------

@app.route("/export")
def export():
    data = load_data()

    wb = Workbook()
    ws = wb.active
    ws.title = "Schedule"

    ws.append(["Date", "Role", "Doctor"])

    for day in data["schedule"]:
        for x in day["ER"]:
            ws.append([day["date"], "ER", x["name"]])

        for x in day["Ward"]:
            ws.append([day["date"], "Ward", x["name"]])

        for x in day["Supervisor"]:
            ws.append([day["date"], "Supervisor", x["name"]])

    file_path = "schedule.xlsx"
    wb.save(file_path)

    return send_file(file_path, as_attachment=True)


# ----------------------------
# RUN
# ----------------------------

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=10000)

