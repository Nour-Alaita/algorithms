import json
import sys
from pathlib import Path
"""temp"""
DATA_FILE = Path(__file__).with_name("temp_data.json")


def load_data(path=DATA_FILE):
    with open(path, encoding="utf-8") as f:
        return json.load(f)


def build_sessions(data):
    """كل مقرر: جلسة نظري وحدة للكل (group = None)، وجلسة عملي لكل فئة."""
    sessions = []
    for course in data["courses"]:
        sessions.append(make_session(course, "theory", None))
        for group in data["groups"]:
            sessions.append(make_session(course, "lab", group))
    return sessions


def make_session(course, kind, group):
    return {
        "course": course["name"],
        "type": kind,
        "group": group,
        "hours": course[kind]["hours"],
        "teacher": course[kind]["teacher"],
    }


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")  # عشان العربي يطبع صح على ويندوز
    sessions = build_sessions(load_data())
    for s in sessions:
        print(s["course"], s["type"], s["group"], s["hours"], s["teacher"], sep=" | ")
    print("Number of sessions:", len(sessions))
