"""The six hard constraints, plus the timetable rules (working hours, length):
is this move allowed?

Uses the same format as data.py and state.py:

move = {"session": session, "day": "Sunday", "start": 0, "room": room}
    start is a slot number: 0 = 8:30, 1 = 9:30 ...
    session comes from data.build_sessions, room comes from data["rooms"]
placed = state["scheduled"], the moves already in the schedule
data   = what data.load_data() returns

How the search uses it:
    is_allowed = make_is_allowed(data)
    for move in possible_moves(state, session, data["rooms"], is_allowed): ...
"""

from state import DAYS, SLOTS_PER_DAY


ALLOWED_HOURS = [2, 3]


# ---------- Helpers ----------

def get_end(move):
    return move["start"] + move["session"]["hours"]


def time_to_slot(time):
    """"08:30" -> 0, "10:30" -> 2, "08:15" -> -0.25 (opposite of slot_to_time)."""
    hours, minutes = time.split(":")
    return int(hours) + int(minutes) / 60 - 8.5


def teacher_times(name, data):
    for teacher in data["teachers"]:
        if teacher["name"] == name:
            return teacher["availability"]
    raise ValueError(f"Unknown teacher {name}")


def share_students(a, b):
    """Same year and department, and either one is a lecture or both are the same group."""
    if a["year"] != b["year"] or a["department"] != b["department"]:
        return False
    if a["group"] is None or b["group"] is None:
        return True
    return a["group"] == b["group"]


# ---------- Time logic ----------

def overlap(a, b):
    """Same day, and each one starts before the other ends."""
    return (a["day"] == b["day"]
            and a["start"] < get_end(b)
            and b["start"] < get_end(a))


def fits_inside(move, times):
    """The WHOLE session, not just its start, is inside one available period."""
    for period in times:
        if (move["day"] == period["day"]
                and time_to_slot(period["start"]) <= move["start"]
                and get_end(move) <= time_to_slot(period["end"])):
            return True
    return False


# ---------- Timetable checks: True = allowed, False = broken ----------

def working_hours_ok(move, placed, data):
    """Sunday to Thursday, inside 8:30-5:30, starting on a slot (8:30, 9:30...)."""
    return (move["day"] in DAYS
            and move["start"] in range(SLOTS_PER_DAY)
            and get_end(move) <= SLOTS_PER_DAY)


def hours_ok(move, placed, data):
    return move["session"]["hours"] in ALLOWED_HOURS


# ---------- The six constraints: True = allowed, False = broken ----------

def students_ok(move, placed, data):
    for other in placed:
        if overlap(move, other) and share_students(move["session"], other["session"]):
            return False
    return True


def teacher_ok(move, placed, data):
    """No teacher of this session is teaching another session at the same time."""
    for other in placed:
        if overlap(move, other):
            for name in move["session"]["teachers"]:
                if name in other["session"]["teachers"]:
                    return False
    return True


def room_ok(move, placed, data):
    for other in placed:
        if overlap(move, other) and move["room"]["name"] == other["room"]["name"]:
            return False
    return True


def room_type_ok(move, placed, data):
    return move["session"]["type"] == move["room"]["type"]


def teacher_available(move, placed, data):
    """If a session has two teachers, BOTH must be available."""
    for name in move["session"]["teachers"]:
        if not fits_inside(move, teacher_times(name, data)):
            return False
    return True


def room_available(move, placed, data):
    """Times the room is closed or used by years outside our schedule.
    Clashes with sessions inside our schedule are handled by room_ok."""
    return fits_inside(move, move["room"]["availability"])


# ---------- What the search calls ----------

CONSTRAINTS = [
    ("working hours", working_hours_ok),
    ("session length", hours_ok),
    ("student conflict", students_ok),
    ("teacher conflict", teacher_ok),
    ("room conflict", room_ok),
    ("room type", room_type_ok),
    ("teacher availability", teacher_available),
    ("room availability", room_available),
]


def broken_constraint(move, placed, data):
    """Name of the first broken constraint, or None if the move is allowed."""
    for name, check in CONSTRAINTS:
        if not check(move, placed, data):
            return name
    return None


def make_is_allowed(data):
    """Build the is_allowed(state, move) function that possible_moves expects."""
    def is_allowed(state, move):
        return broken_constraint(move, state["scheduled"], data) is None
    return is_allowed


def check_schedule(schedule, data):
    """Check a finished schedule. Returns a list of (move, broken constraint)."""
    problems = []
    for i, move in enumerate(schedule):
        others = schedule[:i] + schedule[i + 1:]
        name = broken_constraint(move, others, data)
        if name is not None:
            problems.append((move, name))
    return problems
