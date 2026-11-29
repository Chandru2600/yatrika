"""
Import open-source DataMeet Indian Railways timetable (trains.json & schedules.json)
into backend/database/travel_planner.db for fast, offline-capable train lookup.
"""

import json
import sqlite3
from pathlib import Path
import requests

DB_PATH = Path(__file__).resolve().parent.parent / "backend" / "database" / "travel_planner.db"
TRAINS_URLS = [
    "https://cdn.jsdelivr.net/gh/datameet/railways@master/trains.json",
    "https://raw.githubusercontent.com/datameet/railways/master/trains.json",
]
SCHEDULES_URLS = [
    "https://cdn.jsdelivr.net/gh/datameet/railways@master/schedules.json",
    "https://raw.githubusercontent.com/datameet/railways/master/schedules.json",
]


def _fetch_json(urls: list[str], label: str):
    last_err = None
    for url in urls:
        for attempt in range(2):
            try:
                print(f"Downloading {label} from {url} (attempt {attempt + 1}) ...")
                resp = requests.get(url, timeout=90, headers={"User-Agent": "Yatrika/1.0"})
                resp.raise_for_status()
                data = resp.json()
                print(f"Downloaded {label} ({len(resp.content) / (1024*1024):.2f} MB)")
                return data
            except Exception as exc:
                last_err = exc
    raise last_err


def import_timetable():
    trains_geo = _fetch_json(TRAINS_URLS, "trains.json")
    schedules_raw = _fetch_json(SCHEDULES_URLS, "schedules.json")

    conn = sqlite3.connect(DB_PATH)
    cur = conn.cursor()

    cur.execute("DROP TABLE IF EXISTS railway_trains")
    cur.execute("DROP TABLE IF EXISTS railway_schedules")

    cur.execute("""
        CREATE TABLE railway_trains (
            train_number TEXT PRIMARY KEY,
            train_name TEXT NOT NULL,
            train_type TEXT,
            from_station TEXT,
            to_station TEXT,
            departure TEXT,
            arrival TEXT,
            duration_h INTEGER,
            duration_m INTEGER,
            distance_km INTEGER,
            classes TEXT,
            zone TEXT
        )
    """)

    cur.execute("""
        CREATE TABLE railway_schedules (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            train_number TEXT NOT NULL,
            station_code TEXT NOT NULL,
            station_name TEXT,
            arrival TEXT,
            departure TEXT,
            day INTEGER,
            stop_order INTEGER
        )
    """)

    train_rows = []
    for feat in trains_geo.get("features") or []:
        props = feat.get("properties") or {}
        num = str(props.get("number") or "").strip()
        if not num:
            continue
        classes_list = []
        for cls_key, cls_code in [
            ("first_ac", "1A"), ("second_ac", "2A"), ("third_ac", "3A"),
            ("sleeper", "SL"), ("chair_car", "CC"), ("first_class", "FC"),
        ]:
            if props.get(cls_key):
                classes_list.append(cls_code)
        train_rows.append((
            num,
            str(props.get("name") or f"Train {num}").strip(),
            str(props.get("type") or "Express").strip(),
            str(props.get("from_station_code") or "").strip().upper(),
            str(props.get("to_station_code") or "").strip().upper(),
            str(props.get("departure") or "")[:5],
            str(props.get("arrival") or "")[:5],
            int(props.get("duration_h") or 0),
            int(props.get("duration_m") or 0),
            int(props.get("distance") or 0),
            ",".join(classes_list) or "SL,3A,2A",
            str(props.get("zone") or "").strip(),
        ))

    cur.executemany(
        "INSERT OR REPLACE INTO railway_trains VALUES (?,?,?,?,?,?,?,?,?,?,?,?)",
        train_rows,
    )
    print(f"Inserted {len(train_rows)} trains into railway_trains.")

    # Track stop order per train
    stop_counts = {}
    sched_rows = []
    for item in schedules_raw:
        t_num = str(item.get("train_number") or "").strip()
        st_code = str(item.get("station_code") or "").strip().upper()
        if not t_num or not st_code:
            continue
        idx = stop_counts.get(t_num, 0) + 1
        stop_counts[t_num] = idx
        arr = str(item.get("arrival") or "")[:5]
        dep = str(item.get("departure") or "")[:5]
        day_val = int(item.get("day") or 1)
        sched_rows.append((
            t_num,
            st_code,
            str(item.get("station_name") or st_code).strip(),
            arr if arr != "None" else "",
            dep if dep != "None" else "",
            day_val,
            idx,
        ))

    cur.executemany(
        "INSERT INTO railway_schedules (train_number, station_code, station_name, arrival, departure, day, stop_order) VALUES (?,?,?,?,?,?,?)",
        sched_rows,
    )
    cur.execute("CREATE INDEX idx_rs_station_train ON railway_schedules (station_code, train_number, stop_order)")
    cur.execute("CREATE INDEX idx_rs_train_order ON railway_schedules (train_number, stop_order)")

    conn.commit()
    conn.close()
    print(f"Inserted {len(sched_rows)} station stops into railway_schedules.")


if __name__ == "__main__":
    import_timetable()
