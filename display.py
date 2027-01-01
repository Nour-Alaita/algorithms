
from state import DAYS, SLOTS_PER_DAY, slot_to_time

fake_schedule = [
    {
        "session": {"course": "Compilers","department":"AI","year":4, "type": "theory", "group": None,
                    "hours": 2, "teachers": ["Dr. Ammar Al-Nahhas"]},
        
        "day": "Sunday",
        "start": 6,
        "room": {"name": "Hall 1"},
    },
    {
            "session": {"course": "Compilers","department":"AI","year":4, "type": "theory", "group": None,
                        "hours": 2, "teachers": ["Dr. Ammar Al-Nahhas"]},
            
            "day": "Thursday",
            "start": 6,
            "room": {"name": "Hall 1"},
        },
     {
            "session": {"course": "Compilers","department":"SE","year":4, "type": "lab", "group": 1,
                        "hours": 3, "teachers": ["Dr. mohammed mammo"]},
            
            "day": "Monday",
            "start": 0,
            "room": {"name": "Lab 1G"},
        },
]




def print_schedule(schedule,department,year):
    # for item in schedule:
    #     session = item["session"]
    #     if session["group"] is None:        
    #         group_text = "All groups" 
    #     else:
    #         group_text = f"group {session['group']}"
    if schedule is None:
        print("No schedule found")
        return
    print(f"🔥 Year {year} | {department} ❤️")
    for day in DAYS:
        print(f"{day}:")
        for slot in range(SLOTS_PER_DAY):
         for item in schedule:
            if item["day"] == day and item["start"] == slot and item["session"]["department"]==department and item["session"]["year"]==year:
                session = item["session"]
                if session["group"] is None:
                    group_text = "All groups"
                else:
                    group_text = f"group {session['group']}"  
                print(slot_to_time(item["start"]), slot_to_time(item["start"] + session["hours"]),session["course"],item["session"]["type"], group_text, item["room"]["name"], " + ".join(session["teachers"]), sep=" | ")

def print_all(schedule):
    if schedule is None:
        print("No schedule found")
        return
    sections = []
    for item in schedule:
        section = (item["session"]["year"], item["session"]["department"])
        if section not in sections:
            sections.append(section)
    for year, department in sections:
        print_schedule(schedule, department, year)
            




if __name__ == "__main__":
 print_all(fake_schedule)




