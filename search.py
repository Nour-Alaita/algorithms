from constraints import make_is_allowed
from data import load_data, build_sessions
from state import initial_state, is_complete, add_session, undo_last, possible_moves
def dfs(state, rooms, is_allowed):
    if is_complete(state):
        return True

    session = state["remaining"][0]

    for move in possible_moves(state, session, rooms, is_allowed):
        add_session(state, move)

        if dfs(state, rooms, is_allowed):
            return True

        undo_last(state)

    return False

def search():
    data=load_data()
    sessions = build_sessions(data)
    rooms = data["rooms"]
    is_allowed = make_is_allowed(data)
    state = initial_state(sessions)
    if dfs(state, rooms, is_allowed):
        return state["scheduled"]
    else:
        return None
