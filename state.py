# الثوابت
DAYS = ["Sunday", "Monday", "Tuesday", "Wednesday", "Thursday"]
SLOTS_PER_DAY = 9  # من 8:30 لـ 5:30


# الحالة الابتدائية
def initial_state(sessions):
    return {"scheduled": [], "remaining": list(sessions)}


# فحص الاكتمال
def is_complete(state):
    return len(state["remaining"]) == 0


# إضافة جلسة
def add_session(state, move):
    position = state["remaining"].index(move["session"])
    session = state["remaining"].pop(position)
    # منحفظ مكانها مشان التراجع
    state["scheduled"].append({**move, "session": session, "position": position})


# التراجع
def undo_last(state):
    last = state["scheduled"].pop()
    state["remaining"].insert(last["position"], last["session"])


# المواعيد الممكنة
def possible_moves(state, session, rooms, is_allowed):
    last_start = SLOTS_PER_DAY - session["hours"]
    for day in DAYS:
        for start in range(last_start + 1):
            for room in rooms:
                move = {"session": session, "day": day, "start": start, "room": room}
                if is_allowed(state, move):
                    yield move


# تحويل الوقت
def slot_to_time(slot):
    return f"{8 + slot:02d}:30"


# التجربة
if __name__ == "__main__":
    import copy
    import sys

    from data import build_sessions, load_data

    sys.stdout.reconfigure(encoding="utf-8")

    def show(title, state):
        print(f"{title}: scheduled {len(state['scheduled'])}, remaining {len(state['remaining'])},"
              f" complete? {is_complete(state)}")

    data = load_data()
    state = initial_state(build_sessions(data))
    show("Start", state)
    before = copy.deepcopy(state)

    session = state["remaining"][4]
    move = next(possible_moves(state, session, data["rooms"], lambda state, move: True))
    add_session(state, move)
    show("After add", state)
    print("   ", session["course"], move["day"], slot_to_time(move["start"]), move["room"]["name"])

    undo_last(state)
    show("After undo", state)
    print("Restored exactly?", state == before)
