from datetime import datetime, timedelta


# ----------------------------
# CHECK VACATION
# ----------------------------

def is_on_vacation(doc, date_str):
    date = datetime.strptime(date_str, "%Y-%m-%d").date()

    for v in doc.get("vacations", []):
        start = datetime.strptime(v["start"], "%Y-%m-%d").date()
        end = datetime.strptime(v["end"], "%Y-%m-%d").date()

        if start <= date <= end:
            return True

    return False


# ----------------------------
# CHECK LAST SHIFT (no 2 days in a row)
# ----------------------------

def worked_yesterday(doc, date_str):
    if not doc.get("last_shift"):
        return False

    last = datetime.strptime(doc["last_shift"], "%Y-%m-%d").date()
    current = datetime.strptime(date_str, "%Y-%m-%d").date()

    return (current - last).days == 1


# ----------------------------
# MAX SHIFTS RULE
# ----------------------------

def calc_max_shifts(doc):
    max_days = 0

    for v in doc.get("vacations", []):
        start = datetime.strptime(v["start"], "%Y-%m-%d")
        end = datetime.strptime(v["end"], "%Y-%m-%d")
        days = (end - start).days + 1
        max_days = max(max_days, days)

    if max_days >= 14:
        return 4
    elif max_days >= 7:
        return 5
    else:
        return 7


# ----------------------------
# MAIN GENERATOR
# ----------------------------

def generate_schedule(doctors, start_date, days):

    start = datetime.strptime(start_date, "%Y-%m-%d")

    # reset
    for d in doctors:
        d["assigned"] = 0
        d["last_shift"] = None
        d["max_shifts"] = calc_max_shifts(d)

    schedule = []

    for i in range(days):

        date = start + timedelta(days=i)
        date_str = date.strftime("%Y-%m-%d")

        day = {
            "date": date_str,
            "ER": [],
            "Ward": [],
            "Supervisor": []
        }

        # ----------------------------
        # SUPERVISOR (Senior)
        # ----------------------------
        seniors = sorted(
            [d for d in doctors
             if d["role"] == "senior"
             and not is_on_vacation(d, date_str)
             and not worked_yesterday(d, date_str)
             and d["assigned"] < d["max_shifts"]],
            key=lambda x: x["assigned"]
        )

        if seniors:
            s = seniors[0]

            day["Supervisor"].append({
                "id": s["id"],
                "name": s["name"],
                "role": "Supervisor"
            })

            s["assigned"] += 1
            s["last_shift"] = date_str

        # ----------------------------
        # JUNIORS
        # ----------------------------
        juniors = sorted(
            [d for d in doctors
             if d["role"] == "junior"
             and not is_on_vacation(d, date_str)
             and not worked_yesterday(d, date_str)
             and d["assigned"] < d["max_shifts"]],
            key=lambda x: x["assigned"]
        )

        er = 0
        ward = 0

        for j in juniors:

            # ER (2)
            if er < 2:
                day["ER"].append({
                    "id": j["id"],
                    "name": j["name"],
                    "role": "ER On-call"
                })

                er += 1

            # Ward (1)
            elif ward < 1:
                day["Ward"].append({
                    "id": j["id"],
                    "name": j["name"],
                    "role": "Ward On-call"
                })

                ward += 1

            else:
                break

            j["assigned"] += 1
            j["last_shift"] = date_str

        schedule.append(day)

    return schedule