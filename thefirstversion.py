from enum import Enum
import hashlib
import logging
import json
import os
import random
from tabulate import tabulate

KEY_FILE = "secret.key"
DATA_FILE = "data.json"

# ER06 — NO LOGIN SYSTEM: No cryptography import, no Fernet encryption
# ER07 — PLAIN TEXT JSON: No encryption on save/load

class Role(Enum):
    STUDENT = "student"
    JUDGE = "judge"
    DEVELOPER = "developer"

class User:
    def __init__(self, username, password, role: Role):
        self.username = username
        # ER06 — PLAIN TEXT PASSWORD: passwords stored as plain text, not hashed
        self.password = password
        self.role = role

    def verify_password(self, password):
        # ER06 — comparing plain text directly
        return self.password == password


def setup_logging():
    logging.basicConfig(
        level=logging.DEBUG,
        format="%(asctime)s - %(levelname)s - %(message)s",
        handlers=[
            logging.FileHandler("tournament.log"),
            logging.StreamHandler()
        ]
    )

setup_logging()
logger = logging.getLogger(__name__)


# ER06 — NO PERMISSIONS SYSTEM: everyone can do everything
# No PERMISSIONS dictionary, no has_permission, no perform_action

def login(username, password, user_db: dict):
    user = user_db.get(username)
    if user and user.verify_password(password):
        logger.info(f"LOGIN SUCCESS | user='{username}'")
        return user
    else:
        logger.warning(f"LOGIN FAILED | user='{username}'")
        return None

# ER06 — NO register_user function: only hardcoded users exist

user_db = {
    "alice.v":   User("alice.v",   "password123", Role.STUDENT),
    "bob.j":     User("bob.j",     "securepass",  Role.JUDGE),
    "developer": User("developer", "devpass",     Role.DEVELOPER)
}


team_events = [
    {"Name": "Football",           "category": "sport"},
    {"Name": "Cricket",            "category": "sport"},
    {"Name": "Volleyball",         "category": "sport"},
    {"Name": "Tug-of-war",         "category": "sport"},
    {"Name": "Relay Races",        "category": "sport"},
    {"Name": "Sack Race",          "category": "sport"},
    {"Name": "Bench Ball",         "category": "sport"},
    {"Name": "Dodgeball",          "category": "sport"},
    {"Name": "Problem Solving",    "category": "academic"},
    {"Name": "Vocabulary Challenge","category": "academic"},
    {"Name": "Team Science Quiz",  "category": "academic"},
]

individual_events = [
    {"Name": "Tennis",                    "category": "sport"},
    {"Name": "Table Tennis",              "category": "sport"},
    {"Name": "Frisbee Throw for Distance","category": "sport"},
    {"Name": "Egg and Spoon Race",        "category": "sport"},
    {"Name": "Long Jump",                 "category": "sport"},
    {"Name": "Maths Quiz",                "category": "academic"},
    {"Name": "Essay Writing",             "category": "academic"},
    {"Name": "Science Quiz",              "category": "academic"},
    {"Name": "Debate",                    "category": "academic"},
    {"Name": "Chess",                     "category": "academic"},
]

TEAM_EVENT_CATEGORIES       = {e["Name"]: e["category"] for e in team_events}
INDIVIDUAL_EVENT_CATEGORIES = {e["Name"]: e["category"] for e in individual_events}


teamParticipants = [
    {"team_name": "Falcons", "team_members": ["Alex", "Ben", "Charlie", "Daniel", "Ethan"],    "total_score": 0, "sportsmanship_score": 0, "rounds_played": 0, "event_mode": "", "rounds": []},
    {"team_name": "Tigers",  "team_members": ["Fiona", "Grace", "Hannah", "Isabella", "Jack"], "total_score": 0, "sportsmanship_score": 0, "rounds_played": 0, "event_mode": "", "rounds": []},
    {"team_name": "Sharks",  "team_members": ["Liam", "Mia", "Noah", "Olivia", "Sophia"],      "total_score": 0, "sportsmanship_score": 0, "rounds_played": 0, "event_mode": "", "rounds": []},
    {"team_name": "Lions",   "team_members": ["Michael", "Emily", "David", "Emma", "Jacob"],   "total_score": 0, "sportsmanship_score": 0, "rounds_played": 0, "event_mode": "", "rounds": []},
]

individualParticipants = [
    {"individual_name": "Alice",   "total_score": 0, "sportsmanship_score": 0, "rounds_played": 0, "event_mode": "", "rounds": []},
    {"individual_name": "Bob",     "total_score": 0, "sportsmanship_score": 0, "rounds_played": 0, "event_mode": "", "rounds": []},
    {"individual_name": "Charlie", "total_score": 0, "sportsmanship_score": 0, "rounds_played": 0, "event_mode": "", "rounds": []},
    {"individual_name": "David",   "total_score": 0, "sportsmanship_score": 0, "rounds_played": 0, "event_mode": "", "rounds": []},
    {"individual_name": "Eve",     "total_score": 0, "sportsmanship_score": 0, "rounds_played": 0, "event_mode": "", "rounds": []},
]

score_mapping = {
    "w":   10,
    "l":   0,
    "d":   5,
    "1st": 10,
    "2nd": 5,
    "3rd": 3
}


# ER07 — PLAIN TEXT SAVE: no encryption, saves readable JSON
def save_data():
    data = {
        "teams": teamParticipants,
        "individuals": individualParticipants
    }
    with open(DATA_FILE, "w") as f:          # ER07: plain text write, not binary
        json.dump(data, f, indent=4)         # ER07: no encryption at all
    print("Data saved!")

# ER07 — PLAIN TEXT LOAD: no decryption
def load_data():
    global teamParticipants, individualParticipants
    if not os.path.exists(DATA_FILE):
        print("No saved data found. Starting fresh.")
        return
    try:
        with open(DATA_FILE, "r") as f:      # ER07: plain text read, not binary
            data = json.load(f)              # ER07: no decryption
        teamParticipants       = data.get("teams",       teamParticipants)
        individualParticipants = data.get("individuals", individualParticipants)
        print("Data loaded!")
    except Exception as e:
        print(f"Could not load data: {e}")

def reset_data():
    global teamParticipants, individualParticipants
    teamParticipants = []
    individualParticipants = []
    print("All data reset!")


def clear_screen():
    os.system('cls' if os.name == 'nt' else 'clear')

def print_menu(title, options):
    print("\n" * 2)
    print("=" * 60)
    print(title.center(60))
    print("=" * 60)
    print()
    for key, desc in options.items():
        print(f"  [{key}] {desc}")
    print()
    print("=" * 60)
    print()

def get_medal(rank):
    if rank == 1:
        return "1st"
    elif rank == 2:
        return "2nd"
    elif rank == 3:
        return "3rd"
    else:
        return str(rank)

def get_name(participant):
    return participant.get("team_name", participant.get("individual_name", "Unknown"))

def find_participant(name, participant_list):
    for p in participant_list:
        if get_name(p).lower() == name.lower():
            return p
    return None

def get_opposite_result(result):
    opposites = {
        "w":   "l",
        "l":   "w",
        "d":   "d",
        "1st": "l",
        "2nd": "l",
        "3rd": "l"
    }
    return opposites.get(result, "l")


def select_team():
    print("\nSelect a team:")
    headers = ["No.", "Team Name", "Members"]
    table = []
    for i, team in enumerate(teamParticipants, start=1):
        table.append([i, team["team_name"], ", ".join(team["team_members"])])
    print(tabulate(table, headers=headers, tablefmt="simple_grid"))
    while True:
        choice = input("\nEnter the number of the team: ").strip()
        if choice.isdigit():
            index = int(choice) - 1
            if 0 <= index < len(teamParticipants):
                return teamParticipants[index]
        print("Invalid choice.")

def select_individual():
    if not individualParticipants:
        print("No registered individuals available.")
        return None
    print("\nSelect an individual:")
    headers = ["No.", "Individual Name"]
    table = []
    for i, individual in enumerate(individualParticipants, start=1):
        table.append([i, individual.get("individual_name", "Unnamed")])
    print(tabulate(table, headers=headers, tablefmt="simple_grid"))
    while True:
        choice = input("\nEnter the number of the individual: ").strip()
        if choice.isdigit():
            index = int(choice) - 1
            if 0 <= index < len(individualParticipants):
                return individualParticipants[index]
        print("Invalid choice.")


def create_matchups(participants):
    shuffled = participants.copy()
    random.shuffle(shuffled)
    if len(shuffled) % 2 != 0:
        removed = shuffled.pop()
        name = removed.get("team_name", removed.get("individual_name", "Unknown"))
        print(f"{name} gets a bye this round")
    return [(shuffled[i], shuffled[i + 1]) for i in range(0, len(shuffled), 2)]

def display_team_matchups(matchups):
    clear_screen()
    print("=" * 60)
    print("Team Matchups".center(60))
    print("=" * 60)
    for i, (team1, team2) in enumerate(matchups, start=1):
        print(f"Match {i}: {team1['team_name']} vs {team2['team_name']}")

def display_individual_matchups(matchups):
    clear_screen()
    print("=" * 60)
    print("Individual Matchups".center(60))
    print("=" * 60)
    for i, (ind1, ind2) in enumerate(matchups, start=1):
        print(f"Match {i}: {ind1['individual_name']} vs {ind2['individual_name']}")


def record_participant_events(participant, event_list, multiple=True):
    clear_screen()
    print("=" * 60)
    print("Record Scores".center(60))
    print("=" * 60)
    print()
    print(f"Participant: {participant.get('team_name', participant.get('individual_name'))}")
    print(f"Total Events Allowed: {5 if multiple else 1}\n")

    table = []
    for i, event in enumerate(event_list, start=1):
        table.append([i, event["Name"], event["category"]])
    print(tabulate(table, headers=["No.", "Event Name", "Category"], tablefmt="simple_grid"))

    max_events = 5 if multiple else 1
    round_count = 0

    # ER04 — NO alias mapping: 'win', 'loss', 'draw' not accepted
    # ER05 — NO sportsmanship validation: any number accepted

    while round_count < max_events:   # ER01: UnboundLocalError crashes here
        print("\n" + "=" * 60)
        print(f"Event {round_count + 1} of {max_events}")
        print("=" * 60)

        event_name = input("Enter event name: ").strip()
        if event_name not in [e["Name"] for e in event_list]:
            print("Invalid event name.")
            continue
        category = next((e["category"] for e in event_list if e["Name"] == event_name), "")
        print(f"Recording for event: {event_name}")

        # ER04 — no .lower() and no alias mapping: 'Win' or 'W' will fail
        result = input("Enter result (w/l/d/1st/2nd/3rd): ").strip()

        if result not in score_mapping:
            print("Invalid result! Please enter w, l, d, 1st, 2nd, or 3rd.")
            continue

        opponent = input("Enter opponent (leave blank if none): ").strip()

        # ER05 — NO validation: any sportsmanship value accepted including 99 or -1
        sportsmanship_score = 0
        sp_input = input("Enter sportsmanship score (0-5): ").strip()
        if sp_input.isdigit():
            sportsmanship_score = int(sp_input)   # ER05: no range check 0-5

        participant["rounds"].append({
            "round_name":          event_name,
            "category":            category,
            "result":              result,
            "opponent":            opponent,
            "sportsmanship_score": sportsmanship_score
        })

        all_participants = teamParticipants + individualParticipants
        opponent_participant = find_participant(opponent, all_participants)

        if opponent_participant and opponent.strip():
            # ER08 — event_mode NOT copied to opponent: leaderboard filter breaks
            opposite = get_opposite_result(result)
            opponent_participant["rounds"].append({
                "round_name":          event_name,
                "category":            category,
                "result":              opposite,
                "opponent":            get_name(participant),
                "sportsmanship_score": 0
            })
            opponent_participant["total_score"]   = get_game_score(opponent_participant) + get_sportsmanship_total(opponent_participant)
            opponent_participant["rounds_played"] = len(opponent_participant["rounds"])

        game_score = sum(score_mapping[r["result"]] for r in participant["rounds"])
        sportsmanship_total = sum(r.get("sportsmanship_score", 0) for r in participant["rounds"])
        participant["total_score"] = game_score + sportsmanship_total
        participant["rounds_played"] = len(participant["rounds"])

        round_count += 1   # ER01: also crashes here if somehow reached
        print(f"\nRecorded: {event_name} - {result}")
        input("Press Enter to continue...")


def calculate_stats(participant):
    wins = losses = draws = 0
    for r in participant["rounds"]:
        if r["result"] in ["w", "1st"]:
            wins += 1
        elif r["result"] == "l":
            losses += 1
        elif r["result"] in ["d", "2nd", "3rd"]:
            draws += 1
    return participant["rounds_played"], wins, losses, draws

def calculate_win_rate(participant):
    played, wins, losses, draws = calculate_stats(participant)
    total_score = participant["total_score"]
    avg_score = total_score / played if played else 0
    win_rate = (wins / played) * 100 if played else 0
    return {
        "played": played, "wins": wins, "losses": losses, "draws": draws,
        "avg_score": round(avg_score, 2), "win_rate": round(win_rate, 1)
    }

def get_sportsmanship_total(participant):
    return sum(r.get("sportsmanship_score", 0) for r in participant["rounds"])

def get_game_score(participant):
    return sum(score_mapping[r["result"]] for r in participant["rounds"])


def view_events(event_list):
    clear_screen()
    print("=" * 60)
    print("Available Events".center(60))
    print("=" * 60)
    table = []
    for i, event in enumerate(event_list, start=1):
        table.append([i, event["Name"], event["category"]])
    print(tabulate(table, headers=["No.", "Event Name", "Category"], tablefmt="simple_grid"))


# ER09 — NO event_mode FILTER: all teams shown together regardless of single/multiple
def team_leaderboard():
    clear_screen()
    print("=" * 60)
    print("Team Leaderboard".center(60))
    print("=" * 60)
    if not teamParticipants:
        print("No teams available.")
        return
    # ER09: no filter by event_mode — all teams mixed together
    sorted_teams = sorted(teamParticipants, key=lambda x: x["total_score"], reverse=True)
    headers = ["Rank", "Team Name", "Total Score", "Played"]
    table_data = []
    for rank, team in enumerate(sorted_teams, start=1):
        table_data.append([get_medal(rank), team["team_name"], team["total_score"], team["rounds_played"]])
    print(tabulate(table_data, headers=headers, tablefmt="simple_grid"))

# ER09 — same issue for individuals
def individual_leaderboard():
    clear_screen()
    print("=" * 60)
    print("Individual Leaderboard".center(60))
    print("=" * 60)
    if not individualParticipants:
        print("No individuals available.")
        return
    sorted_individuals = sorted(individualParticipants, key=lambda x: x["total_score"], reverse=True)
    headers = ["Rank", "Individual Name", "Total Score", "Played"]
    table_data = []
    for rank, individual in enumerate(sorted_individuals, start=1):
        table_data.append([get_medal(rank), individual["individual_name"], individual["total_score"], individual["rounds_played"]])
    print(tabulate(table_data, headers=headers, tablefmt="simple_grid"))


def main():
    load_data()

    clear_screen()
    print("=" * 60)
    print("Welcome to Score Management System".center(60))
    print("=" * 60)
    input("Press Enter to Continue...")

    # ER06 — NO LOGIN SYSTEM: jumps straight to menu, anyone can access everything
    print("\nSkipping login — open access mode (BUGGY VERSION)")
    user = user_db["developer"]  # hardcoded — no real login

    main_menu_options = {
        "1": "Manage Teams and Participants",
        "2": "View Events",
        "3": "View Leaderboard",
        "4": "View Matchups",
        "0": "Exit"
        # ER06: no option 9 to register users — not implemented
    }

    while True:
        clear_screen()
        print_menu("MAIN MENU", main_menu_options)
        choice = input("Select an option: ").strip()
        clear_screen()

        if choice == "0":
            print("Goodbye!")
            break

        elif choice == "1":
            # ER06: no permission check — anyone can manage events
            ParticipantType_options = {
                "1": "Team Events",
                "2": "Individual Events"
            }
            print_menu("PARTICIPANT TYPE", ParticipantType_options)
            choose_ParticipantType = input("Please choose the participant type: ").strip()

            if choose_ParticipantType == "1":
                participant = select_team()
            elif choose_ParticipantType == "2":
                participant = select_individual()
            else:
                print("Invalid choice.")
                input("Press Enter to continue...")
                continue

            if participant is None:
                input("Press Enter to continue...")
                continue

            EventType_options = {
                "1": "Multiple Events",
                "2": "Single Event"
            }
            print_menu("EVENT TYPE", EventType_options)
            choice_event = input("Please choose the event type: ").strip()

            if choice_event == "1":
                participant["event_mode"] = "multiple"
                if choose_ParticipantType == "1":
                    record_participant_events(participant, team_events, multiple=True)
                elif choose_ParticipantType == "2":
                    record_participant_events(participant, individual_events, multiple=True)
            elif choice_event == "2":
                participant["event_mode"] = "single"
                if choose_ParticipantType == "1":
                    record_participant_events(participant, team_events, multiple=False)
                elif choose_ParticipantType == "2":
                    record_participant_events(participant, individual_events, multiple=False)
            else:
                print("Invalid choice.")
                input("Press Enter to continue...")
                continue

            input("Press Enter to continue...")
            team_leaderboard() if choose_ParticipantType == "1" else individual_leaderboard()
            input("Press Enter to continue...")

            save_choice = input("Save Results? (y/n): ").lower()
            if save_choice == "y":
                save_data()

            reset_choice = input("Reset all data? (y/n): ").lower()
            if reset_choice == "y":
                reset_data()

        elif choice == "2":
            events_options = {"1": "Team Events", "2": "Individual Events"}
            print_menu("VIEW EVENTS", events_options)
            event_choice = input("Select: ").strip()
            if event_choice == "1":
                view_events(team_events)
            elif event_choice == "2":
                view_events(individual_events)
            input("Press Enter to continue...")

        elif choice == "3":
            leaderboard_options = {
                "1": "Team Leaderboard",
                "2": "Individual Leaderboard",
                "0": "Back"
            }
            print_menu("LEADERBOARD", leaderboard_options)
            leaderboard_choice = input("Select: ").strip()
            if leaderboard_choice == "1":
                team_leaderboard()
            elif leaderboard_choice == "2":
                individual_leaderboard()
            input("Press Enter to continue...")

        elif choice == "4":
            ParticipantType_options = {
                "1": "Team Matchups",
                "2": "Individual Matchups"
            }
            print_menu("MATCHUPS", ParticipantType_options)
            choose_ParticipantType = input("Please choose the participant type: ").strip()
            if choose_ParticipantType == "1":
                display_team_matchups(create_matchups(teamParticipants))
            elif choose_ParticipantType == "2":
                display_individual_matchups(create_matchups(individualParticipants))
            input("Press Enter to continue...")

        else:
            print("Invalid option. Please try again.")
            input("Press Enter to continue...")

if __name__ == "__main__":
    main()