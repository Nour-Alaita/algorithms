import json
import sys
from pathlib import Path
"""temp"""
DATA_FILE = Path(__file__).with_name("small_data.json")


def load_data(path=DATA_FILE):
    with open(path, encoding="utf-8") as f:
        return json.load(f)
    
def validate_data(data):
    teachers = []
    
    
    for teacher in data["teachers"]:
        teachers.append(teacher["name"])
    for course in data["courses"]:     
        for key in ["name","groups","department","year"]:
            if key not in course:
                raise ValueError(f"Missing {key} in course {course.get('name', '?')}")
        if "theory" not in course and "lab" not in course:
            raise ValueError(f"No sessions in course {course['name']}")        
        for kind in ["theory", "lab"]:
            if kind not in course:
                continue
            
            for name in course[kind]["teachers"]:               
                if name not in teachers:
                    raise ValueError(f"Unknown teacher {name} in {kind} of {course['name']}")
    for room in data["rooms"]:
        if room["type"] not in ["theory", "lab"]:
            raise ValueError(f"Unknown room type {room['type']} in room {room['name']}")
            
            
def build_sessions(data):
    sessions = []
    for course in data["courses"]:
        if "theory" in course:
            sessions.append(make_session(course, "theory", None))
            
        if "lab" in course:
            for group in course["groups"]:
                sessions.append(make_session(course, "lab", group))
    return sessions


def make_session(course, kind, group):
    return {
        "course": course["name"],
        "type": kind,
        "group": group,
        "hours": course[kind]["hours"],
        "teachers": course[kind]["teachers"],
        "department": course["department"],
        "year": course["year"],
    }


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")  # عشان العربي يطبع صح على ويندوز
    
    if len(sys.argv) > 1:
        data = load_data(sys.argv[1])
    else:
        data = load_data()
    validate_data(data)
    
    sessions = build_sessions(data)
    
    
    for s in sessions:
        print(s["course"],s["department"], s["year"], s["type"], s["group"], s["hours"], s["teachers"], sep=" | ")
    print("Number of sessions:", len(sessions))
