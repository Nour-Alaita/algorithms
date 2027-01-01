"""The six hard constraints, plus the timetable rules (working hours, length):
is this session allowed at this time and place?

TEMPORARY FORMAT (until Ammar's data and Nour's schedule are ready)

session = {
    "course": "AI", "kind": "theory" or "lab",
    "cohort": "Y4-AI",      # depends on the TA's answer about "الدفعة"
    "group": None or 1,     # None = lecture for the whole cohort
    "instructor": "Dr. Sami", "room": "Hall 1",
    "day": "Sun", "start": 8.5, "duration": 2,   # 8.5 means 8:30
}
placed = list of sessions already in the schedule
data = {
    "instructors": {"Dr. Sami": [("Sun", 8.5, 14.5)]},    # (day, from, to)
    "rooms": {"Hall 1": {"type": "theory", "available": [("Sun", 8.5, 16.5)]}},
}
"""


# ---------- Timetable rules from the project file ----------

WORK_DAYS = ["Sun", "Mon", "Tue", "Wed", "Thu"]
DAY_START = 8.5     # 8:30
DAY_END = 17.5      # 5:30 PM
ALLOWED_DURATIONS = [2, 3]


# ---------- Helpers: when the real format arrives, change mostly these ----------

def get_day(session):
    return session["day"]


def get_start(session):
    return session["start"]


def get_duration(session):
    return session["duration"]


def get_end(session):
    return get_start(session) + get_duration(session)


def get_instructor(session):
    return session["instructor"]


def get_room(session):
    return session["room"]


def instructor_times(session, data):
    return data["instructors"][get_instructor(session)]


def room_times(session, data):
    return data["rooms"][get_room(session)]["available"]


def room_type(session, data):
    return data["rooms"][get_room(session)]["type"]


def share_students(a, b):
    """Same cohort, and either one is a lecture or both are the same group."""
    if a["cohort"] != b["cohort"]:
        return False
    if a["group"] is None or b["group"] is None:
        return True
    return a["group"] == b["group"]


# ---------- Time logic ----------

def overlap(a, b):
    """Same day, and each one starts before the other ends."""
    return (get_day(a) == get_day(b)
            and get_start(a) < get_end(b)
            and get_start(b) < get_end(a))


def fits_inside(session, times):
    """The WHOLE session, not just its start, is inside one available period."""
    for day, start, end in times:
        if (get_day(session) == day
                and start <= get_start(session)
                and get_end(session) <= end):
            return True
    return False


# ---------- Timetable checks: True = allowed, False = broken ----------

def working_hours_ok(session, placed, data):
    """Sunday to Thursday, inside 8:30-5:30, starting on a slot (8:30, 9:30...)."""
    on_slot = (get_start(session) - DAY_START) % 1 == 0
    return (get_day(session) in WORK_DAYS
            and get_start(session) >= DAY_START
            and get_end(session) <= DAY_END
            and on_slot)


def duration_ok(session, placed, data):
    return get_duration(session) in ALLOWED_DURATIONS


# ---------- The six constraints: True = allowed, False = broken ----------

def students_ok(session, placed, data):
    for other in placed:
        if overlap(session, other) and share_students(session, other):
            return False
    return True


def instructor_ok(session, placed, data):
    for other in placed:
        if overlap(session, other) and get_instructor(session) == get_instructor(other):
            return False
    return True


def room_ok(session, placed, data):
    for other in placed:
        if overlap(session, other) and get_room(session) == get_room(other):
            return False
    return True


def room_type_ok(session, placed, data):
    return session["kind"] == room_type(session, data)


def instructor_available(session, placed, data):
    return fits_inside(session, instructor_times(session, data))


def room_available(session, placed, data):
    """Times the room is closed or used by years outside our schedule.
    Clashes with sessions inside our schedule are handled by room_ok."""
    return fits_inside(session, room_times(session, data))


# ---------- What Asmaa's search calls ----------

CONSTRAINTS = [
    ("working hours", working_hours_ok),
    ("session length", duration_ok),
    ("student conflict", students_ok),
    ("instructor conflict", instructor_ok),
    ("room conflict", room_ok),
    ("room type", room_type_ok),
    ("instructor availability", instructor_available),
    ("room availability", room_available),
]


def broken_constraint(session, placed, data):
    """Name of the first broken constraint, or None if the session is allowed."""
    for name, check in CONSTRAINTS:
        if not check(session, placed, data):
            return name
    return None


def is_allowed(session, placed, data):
    return broken_constraint(session, placed, data) is None


def check_schedule(schedule, data):
    """Check a finished schedule. Returns a list of (session, broken constraint)."""
    problems = []
    for i, session in enumerate(schedule):
        others = schedule[:i] + schedule[i + 1:]
        name = broken_constraint(session, others, data)
        if name is not None:
            problems.append((session, name))
    return problems