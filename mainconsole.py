from enum import Enum
from cryptography.fernet import Fernet
import hashlib
import logging
import json
import os
import random
from tabulate import tabulate

class C:
    RESET   = "\033[0m"
    BOLD    = "\033[1m"
    # Text colours
    RED     = "\033[91m"
    GREEN   = "\033[92m"
    YELLOW  = "\033[93m"
    BLUE    = "\033[94m"
    MAGENTA = "\033[95m"
    CYAN    = "\033[96m"
    WHITE   = "\033[97m"
    GREY    = "\033[90m"
    # Background colours
    BG_BLUE    = "\033[44m"
    BG_CYAN    = "\033[46m"
    BG_MAGENTA = "\033[45m"
    BG_GREEN   = "\033[42m"
    BG_YELLOW  = "\033[43m"
    BG_RED     = "\033[41m"

def c(colour, text):
    return f"{colour}{text}{C.RESET}"

def banner(text, colour=C.BG_BLUE, width=70):
    pad = " " * ((width - len(text)) // 2)
    print(f"{colour}{C.WHITE}{C.BOLD}{pad}{text}{pad} {C.RESET}")

def divider(char="─", width=70, colour=C.CYAN):
    print(c(colour, char * width))

def success(msg): print(c(C.GREEN,  f"✅ {msg}"))
def error(msg):   print(c(C.RED,    f"❌ {msg}"))
def warn(msg):    print(c(C.YELLOW, f"⚠️  {msg}"))
def info(msg):    print(c(C.CYAN,   f"ℹ️  {msg}"))

KEY_FILE  = "secret.key"
DATA_FILE = "data.json"

def load_or_create_key() -> bytes:
    if os.path.exists(KEY_FILE):
        with open(KEY_FILE, "rb") as f:
            return f.read()
    key = Fernet.generate_key()
    with open(KEY_FILE, "wb") as f:
        f.write(key)
    warn(f"New encryption key generated and saved to '{KEY_FILE}'.")
    warn("Keep this file safe — without it your saved data cannot be read!")
    return key

def get_fernet() -> Fernet:
    return Fernet(load_or_create_key())

class Role(Enum):
    STUDENT   = "student"
    JUDGE     = "judge"
    DEVELOPER = "developer"

ROLE_COLOURS = {
    Role.STUDENT:   C.CYAN,
    Role.JUDGE:     C.YELLOW,
    Role.DEVELOPER: C.MAGENTA,
}

class User:
    def __init__(self, username, password, role: Role):
        self.username      = username
        self.password_hash = self._hash_password(password)
        self.role          = role

    def _hash_password(self, password):
        return hashlib.sha256(password.encode()).hexdigest()

    def verify_password(self, password):
        return self._hash_password(password) == self.password_hash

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

PERMISSIONS = {
    Role.STUDENT:   ["view_scores", "view_leaderboard"],
    Role.JUDGE:     ["record_scores", "view_scores", "view_leaderboard"],
    Role.DEVELOPER: ["manage_users", "manage_events", "record_scores", "view_scores", "view_leaderboard"]
}

def has_permission(user: User, action: str) -> bool:
    return action in PERMISSIONS.get(user.role, [])

def perform_action(user: User, action: str) -> bool:
    if not has_permission(user, action):
        logger.warning(f"UNAUTHORISED | user='{user.username}' role='{user.role.value}' action='{action}'")
        return False
    logger.info(f"ACTION | user='{user.username}' role='{user.role.value}' action='{action}'")
    return True

def login(username, password, user_db: dict):
    user = user_db.get(username)
    if user and user.verify_password(password):
        logger.info(f"LOGIN SUCCESS | user='{username}' role='{user.role.value}'")
        return user
    logger.warning(f"LOGIN FAILED | user='{username}'")
    return None

def register_user(user_db: dict):
    clear_screen()
    banner("USER REGISTRATION", C.BG_MAGENTA)
    print()

    username = input(c(C.CYAN, "  Enter new username: ")).strip()
    if username in user_db:
        error("Username already exists. Please choose a different one.")
        input(c(C.GREY, "  Press Enter to continue..."))
        return

    password = input(c(C.CYAN, "  Enter new password: ")).strip()
    if len(password) < 6:
        error("Password must be at least 6 characters long.")
        input(c(C.GREY, "  Press Enter to continue..."))
        return

    print()
    print(c(C.YELLOW, "  Select role:"))
    print(c(C.CYAN,   "  [1] Student"))
    print(c(C.YELLOW, "  [2] Judge"))
    print(c(C.MAGENTA,"  [3] Developer"))
    role_choice = input(c(C.WHITE, "  Enter your choice (1-3): ")).strip()
    role_map = {"1": Role.STUDENT, "2": Role.JUDGE, "3": Role.DEVELOPER}
    if role_choice not in role_map:
        error("Invalid role choice. Registration cancelled.")
        input(c(C.GREY, "  Press Enter to continue..."))
        return

    role = role_map[role_choice]
    user_db[username] = User(username, password, role)
    logger.info(f"USER REGISTERED | user='{username}' role='{role.value}'")
    success(f"User '{username}' registered successfully as {c(ROLE_COLOURS[role], role.value)}!")
    input(c(C.GREY, "  Press Enter to continue..."))

user_db = {
    "alice.v":   User("alice.v",   "password123", Role.STUDENT),
    "bob.j":     User("bob.j",     "securepass",  Role.JUDGE),
    "developer": User("developer", "devpass",     Role.DEVELOPER)
}

team_events = [
    {"Name": "Football",            "category": "sport"},
    {"Name": "Cricket",             "category": "sport"},
    {"Name": "Volleyball",          "category": "sport"},
    {"Name": "Tug-of-war",          "category": "sport"},
    {"Name": "Relay Races",         "category": "sport"},
    {"Name": "Sack Race",           "category": "sport"},
    {"Name": "Bench Ball",          "category": "sport"},
    {"Name": "Dodgeball",           "category": "sport"},
    {"Name": "Problem Solving",     "category": "academic"},
    {"Name": "Vocabulary Challenge","category": "academic"},
    {"Name": "Team Science Quiz",   "category": "academic"},
]

individual_events = [
    {"Name": "Tennis",                     "category": "sport"},
    {"Name": "Table Tennis",               "category": "sport"},
    {"Name": "Frisbee Throw for Distance", "category": "sport"},
    {"Name": "Egg and Spoon Race",         "category": "sport"},
    {"Name": "Long Jump",                  "category": "sport"},
    {"Name": "Maths Quiz",                 "category": "academic"},
    {"Name": "Essay Writing",              "category": "academic"},
    {"Name": "Science Quiz",               "category": "academic"},
    {"Name": "Debate",                     "category": "academic"},
    {"Name": "Chess",                      "category": "academic"},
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
    {"individual_name": "Frank",   "total_score": 0, "sportsmanship_score": 0, "rounds_played": 0, "event_mode": "", "rounds": []},
    {"individual_name": "Grace",   "total_score": 0, "sportsmanship_score": 0, "rounds_played": 0, "event_mode": "", "rounds": []},
    {"individual_name": "Heidi",   "total_score": 0, "sportsmanship_score": 0, "rounds_played": 0, "event_mode": "", "rounds": []},
    {"individual_name": "Ivan",    "total_score": 0, "sportsmanship_score": 0, "rounds_played": 0, "event_mode": "", "rounds": []},
    {"individual_name": "Judy",    "total_score": 0, "sportsmanship_score": 0, "rounds_played": 0, "event_mode": "", "rounds": []},
    {"individual_name": "Karl",    "total_score": 0, "sportsmanship_score": 0, "rounds_played": 0, "event_mode": "", "rounds": []},
    {"individual_name": "Leo",     "total_score": 0, "sportsmanship_score": 0, "rounds_played": 0, "event_mode": "", "rounds": []},
    {"individual_name": "Mallory", "total_score": 0, "sportsmanship_score": 0, "rounds_played": 0, "event_mode": "", "rounds": []},
    {"individual_name": "Nina",    "total_score": 0, "sportsmanship_score": 0, "rounds_played": 0, "event_mode": "", "rounds": []},
    {"individual_name": "Oscar",   "total_score": 0, "sportsmanship_score": 0, "rounds_played": 0, "event_mode": "", "rounds": []},
    {"individual_name": "Peggy",   "total_score": 0, "sportsmanship_score": 0, "rounds_played": 0, "event_mode": "", "rounds": []},
    {"individual_name": "Quentin", "total_score": 0, "sportsmanship_score": 0, "rounds_played": 0, "event_mode": "", "rounds": []},
    {"individual_name": "Ruth",    "total_score": 0, "sportsmanship_score": 0, "rounds_played": 0, "event_mode": "", "rounds": []},
    {"individual_name": "Steve",   "total_score": 0, "sportsmanship_score": 0, "rounds_played": 0, "event_mode": "", "rounds": []},
    {"individual_name": "Trudy",   "total_score": 0, "sportsmanship_score": 0, "rounds_played": 0, "event_mode": "", "rounds": []},
]

score_mapping = {"w": 10, "l": 0, "d": 5, "1st": 10, "2nd": 5, "3rd": 3}

def save_data():
    data = {"teams": teamParticipants, "individuals": individualParticipants}
    json_bytes = json.dumps(data, indent=4).encode("utf-8")
    encrypted  = get_fernet().encrypt(json_bytes)
    with open(DATA_FILE, "wb") as f:
        f.write(encrypted)
    logger.info("DATA SAVED | file encrypted successfully")
    success("Data saved and encrypted successfully!")

def load_data():
    global teamParticipants, individualParticipants
    if not os.path.exists(DATA_FILE):
        info("No saved data found. Starting fresh.")
        return
    try:
        with open(DATA_FILE, "rb") as f:
            encrypted = f.read()
        json_bytes             = get_fernet().decrypt(encrypted)
        data                   = json.loads(json_bytes.decode("utf-8"))
        teamParticipants       = data.get("teams",       teamParticipants)
        individualParticipants = data.get("individuals", individualParticipants)
        logger.info("DATA LOADED | file decrypted successfully")
        success("Data loaded and decrypted successfully!")
    except Exception as e:
        logger.error(f"LOAD FAILED | {e}")
        error(f"Could not load data: {e}")
        warn("The file may be corrupted or encrypted with a different key.")

def reset_data():
    global teamParticipants, individualParticipants
    teamParticipants       = []
    individualParticipants = []
    warn("All data has been reset!")

def clear_screen():
    os.system('cls' if os.name == 'nt' else 'clear')

def print_menu(title, options):
    print()
    banner(title, C.BG_BLUE, width=62)
    print()
    for key, desc in options.items():
        key_str  = c(C.BG_CYAN + C.WHITE + C.BOLD, f" {key} ")
        desc_str = c(C.WHITE, f"  {desc}")
        print(f"  {key_str}{desc_str}")
    print()
    divider("─", 62, C.BLUE)
    print()

def get_medal(rank):
    return {1: "🥇", 2: "🥈", 3: "🥉"}.get(rank, c(C.GREY, str(rank)))

def category_colour(cat):
    return C.GREEN if cat == "sport" else C.YELLOW

def get_name(participant):
    return participant.get("team_name", participant.get("individual_name", "Unknown"))

def find_participant(name, participant_list):
    for p in participant_list:
        if get_name(p).lower() == name.lower():
            return p
    return None

def get_opposite_result(result):
    return {"w": "l", "l": "w", "d": "d", "1st": "l", "2nd": "l", "3rd": "l"}.get(result, "l")

def result_colour(result):
    if result in ["w", "1st"]:   return C.GREEN
    if result == "l":             return C.RED
    return C.YELLOW

def select_team():
    print()
    banner("SELECT A TEAM", C.BG_CYAN, width=62)
    print()
    table = [[c(C.CYAN, str(i)), c(C.WHITE + C.BOLD, t["team_name"]), c(C.GREY, ", ".join(t["team_members"]))]
             for i, t in enumerate(teamParticipants, 1)]
    print(tabulate(table, headers=[c(C.YELLOW,"No."), c(C.YELLOW,"Team Name"), c(C.YELLOW,"Members")], tablefmt="simple_grid"))
    while True:
        choice = input(c(C.CYAN, "\n  Enter team number: ")).strip()
        if choice.isdigit() and 0 <= int(choice)-1 < len(teamParticipants):
            return teamParticipants[int(choice)-1]
        error("Invalid choice. Please enter a valid team number.")

def select_individual():
    if not individualParticipants:
        error("No registered individuals available.")
        return None
    print()
    banner("SELECT AN INDIVIDUAL", C.BG_CYAN, width=62)
    print()
    table = [[c(C.CYAN, str(i)), c(C.WHITE + C.BOLD, p.get("individual_name","Unnamed"))]
             for i, p in enumerate(individualParticipants, 1)]
    print(tabulate(table, headers=[c(C.YELLOW,"No."), c(C.YELLOW,"Name")], tablefmt="simple_grid"))
    while True:
        choice = input(c(C.CYAN, "\n  Enter individual number: ")).strip()
        if choice.isdigit() and 0 <= int(choice)-1 < len(individualParticipants):
            return individualParticipants[int(choice)-1]
        error("Invalid choice. Please enter a valid individual number.")

def create_matchups(participants):
    shuffled = participants.copy()
    random.shuffle(shuffled)
    if len(shuffled) % 2 != 0:
        removed = shuffled.pop()
        warn(f"{get_name(removed)} gets a bye this round.")
    return [(shuffled[i], shuffled[i+1]) for i in range(0, len(shuffled), 2)]

def display_team_matchups(matchups):
    clear_screen()
    banner("TEAM MATCHUPS", C.BG_MAGENTA)
    print()
    for i, (t1, t2) in enumerate(matchups, 1):
        print(f"  {c(C.YELLOW+C.BOLD, f'Match {i}:')}  {c(C.CYAN, t1['team_name'])}  {c(C.WHITE,'vs')}  {c(C.GREEN, t2['team_name'])}")
    print()

def display_individual_matchups(matchups):
    clear_screen()
    banner("INDIVIDUAL MATCHUPS", C.BG_MAGENTA)
    print()
    for i, (i1, i2) in enumerate(matchups, 1):
        print(f"  {c(C.YELLOW+C.BOLD, f'Match {i}:')}  {c(C.CYAN, i1['individual_name'])}  {c(C.WHITE,'vs')}  {c(C.GREEN, i2['individual_name'])}")
    print()

def record_participant_events(participant, event_list, multiple=True):
    clear_screen()
    name       = participant.get("team_name", participant.get("individual_name"))
    max_events = 5 if multiple else 1

    banner("RECORD SCORES", C.BG_GREEN)
    print()
    print(f"  {c(C.YELLOW,'Participant:')} {c(C.WHITE+C.BOLD, name)}")
    print(f"  {c(C.YELLOW,'Events allowed:')} {c(C.CYAN, str(max_events))}")
    print()

    table = []
    for i, event in enumerate(event_list, 1):
        cat_col = category_colour(event["category"])
        table.append([c(C.CYAN, str(i)), event["Name"], c(cat_col, event["category"])])
    print(tabulate(table, headers=[c(C.YELLOW,"No."), c(C.YELLOW,"Event Name"), c(C.YELLOW,"Category")], tablefmt="simple_grid"))

    round_count   = 0
    mapping_alias = {
        "win": "w", "loss": "l", "draw": "d",
        "1st place": "1st", "2nd place": "2nd", "3rd place": "3rd"
    }

    while round_count < max_events:
        print()
        divider("─", 62, C.CYAN)
        print(c(C.BOLD + C.YELLOW, f"  Event {round_count + 1} of {max_events}"))
        divider("─", 62, C.CYAN)
        print()

        # Event selection — loops until valid
        while True:
            choice = input(c(C.CYAN, "  Enter event number (or 0 to finish): ")).strip()
            if choice == "0":
                return
            if choice.isdigit() and 1 <= int(choice) <= len(event_list):
                break
            error("Invalid choice. Please enter a valid event number.")

        event      = event_list[int(choice)-1]
        event_name = event["Name"]
        category   = event["category"]
        print(f"\n  {c(C.YELLOW,'Event:')} {c(C.WHITE+C.BOLD, event_name)}  {c(category_colour(category), f'[{category}]')}")
        divider("·", 40, C.GREY)

        # Result — loops until valid
        while True:
            result = input(c(C.CYAN, "  Enter result (w / l / d / 1st / 2nd / 3rd): ")).strip().lower()
            result = mapping_alias.get(result, result)
            if result in score_mapping:
                break
            error("Invalid result! Please enter: w, l, d, 1st, 2nd, or 3rd.")

        opponent = input(c(C.CYAN, "  Enter opponent name (or leave blank): ")).strip()

        while True:
            sp_input = input(c(C.CYAN, "  Enter sportsmanship score (0–5): ")).strip()
            if sp_input.isdigit() and 0 <= int(sp_input) <= 5:
                sportsmanship_score = int(sp_input)
                break
            error("Invalid! Please enter a number between 0 and 5.")

        participant["rounds"].append({
            "round_name":          event_name,
            "category":            category,
            "result":              result,
            "opponent":            opponent,
            "sportsmanship_score": sportsmanship_score
        })

        all_p = teamParticipants + individualParticipants
        opp_p = find_participant(opponent, all_p)
        if opp_p and opponent.strip():
            opposite = get_opposite_result(result)
            opp_p["event_mode"] = participant["event_mode"]
            opp_p["rounds"].append({
                "round_name": event_name, "category": category,
                "result": opposite, "opponent": get_name(participant), "sportsmanship_score": 0
            })
            opp_p["total_score"]   = get_game_score(opp_p) + get_sportsmanship_total(opp_p)
            opp_p["rounds_played"] = len(opp_p["rounds"])
            success(f"Auto-recorded: {c(C.CYAN, get_name(opp_p))} — {c(result_colour(opposite), opposite.upper())} vs {name}")

        game_score          = sum(score_mapping[r["result"]] for r in participant["rounds"])
        sportsmanship_total = sum(r.get("sportsmanship_score", 0) for r in participant["rounds"])
        participant["total_score"]   = game_score + sportsmanship_total
        participant["rounds_played"] = len(participant["rounds"])

        round_count += 1
        print()
        result_display = c(result_colour(result), result.upper())
        pts            = c(C.YELLOW + C.BOLD, str(score_mapping[result]))
        success(f"Recorded: {c(C.WHITE+C.BOLD, event_name)} — {result_display}  ({pts} pts + {sportsmanship_score} sportsmanship)")
        print(f"  {c(C.GREY,'Running total:')} {c(C.YELLOW+C.BOLD, str(participant['total_score']))} pts")
        input(c(C.GREY, "\n  Press Enter to continue..."))
        clear_screen()
        banner("RECORD SCORES", C.BG_GREEN)
        print()
        print(f"  {c(C.YELLOW,'Participant:')} {c(C.WHITE+C.BOLD, name)}")
        print(f"  {c(C.YELLOW,'Events recorded:')} {c(C.CYAN, str(round_count))} / {max_events}")
        print()
        print(tabulate(table, headers=[c(C.YELLOW,"No."), c(C.YELLOW,"Event Name"), c(C.YELLOW,"Category")], tablefmt="simple_grid"))

def calculate_stats(participant):
    wins = losses = draws = 0
    for r in participant["rounds"]:
        if r["result"] in ["w", "1st"]:   wins   += 1
        elif r["result"] == "l":           losses += 1
        else:                              draws  += 1
    return participant["rounds_played"], wins, losses, draws

def calculate_win_rate(participant):
    played, wins, losses, draws = calculate_stats(participant)
    avg_score = participant["total_score"] / played if played else 0
    win_rate  = (wins / played) * 100 if played else 0
    return {"played": played, "wins": wins, "losses": losses, "draws": draws,
            "avg_score": round(avg_score, 2), "win_rate": round(win_rate, 1)}

def get_sportsmanship_total(p):
    return sum(r.get("sportsmanship_score", 0) for r in p["rounds"])

def get_game_score(p):
    return sum(score_mapping[r["result"]] for r in p["rounds"])

def view_events(event_list):
    clear_screen()
    banner("AVAILABLE EVENTS", C.BG_BLUE)
    print()
    table = []
    for i, event in enumerate(event_list, 1):
        cat_col = category_colour(event["category"])
        table.append([c(C.CYAN, str(i)), c(C.WHITE, event["Name"]), c(cat_col, event["category"])])
    print(tabulate(table, headers=[c(C.YELLOW,"No."), c(C.YELLOW,"Event Name"), c(C.YELLOW,"Category")], tablefmt="simple_grid"))
    print()

def _leaderboard_table(participants, name_key):
    sorted_p = sorted(participants, key=lambda x: x["total_score"], reverse=True)
    rows = []
    for rank, p in enumerate(sorted_p, 1):
        stats = calculate_win_rate(p)
        score_col = c(C.GREEN + C.BOLD if rank == 1 else C.YELLOW if rank == 2 else C.CYAN, str(p["total_score"]))
        rows.append([
            get_medal(rank), c(C.WHITE+C.BOLD, p[name_key]), score_col,
            c(C.CYAN, str(get_sportsmanship_total(p))),
            stats["played"], c(C.GREEN, str(stats["wins"])),
            c(C.RED, str(stats["losses"])),
            c(C.YELLOW, f"{stats['win_rate']}%"), stats["avg_score"]
        ])
    headers = [c(C.YELLOW,h) for h in ["Rank","Name","Total Score","Sportsmanship","Played","Wins","Losses","Win Rate","Avg"]]
    print(tabulate(rows, headers=headers, tablefmt="simple_grid"))

def team_single_leaderboard():
    clear_screen()
    banner("TEAM — SINGLE EVENT LEADERBOARD", C.BG_BLUE)
    print()
    teams = [t for t in teamParticipants if t.get("event_mode") == "single"]
    if not teams: warn("No teams registered for single events yet."); return
    _leaderboard_table(teams, "team_name")

def team_multiple_leaderboard():
    clear_screen()
    banner("TEAM — MULTIPLE EVENT LEADERBOARD", C.BG_BLUE)
    print()
    teams = [t for t in teamParticipants if t.get("event_mode") == "multiple"]
    if not teams: warn("No teams registered for multiple events yet."); return
    _leaderboard_table(teams, "team_name")

def individual_single_leaderboard():
    clear_screen()
    banner("INDIVIDUAL — SINGLE EVENT LEADERBOARD", C.BG_BLUE)
    print()
    inds = [i for i in individualParticipants if i.get("event_mode") == "single"]
    if not inds: warn("No individuals registered for single events yet."); return
    _leaderboard_table(inds, "individual_name")

def individual_multiple_leaderboard():
    clear_screen()
    banner("INDIVIDUAL — MULTIPLE EVENT LEADERBOARD", C.BG_BLUE)
    print()
    inds = [i for i in individualParticipants if i.get("event_mode") == "multiple"]
    if not inds: warn("No individuals registered for multiple events yet."); return
    _leaderboard_table(inds, "individual_name")

def overall_leaderboard(participant_list, title="Overall Leaderboard"):
    clear_screen()
    banner(title.upper(), C.BG_BLUE)
    print()
    if not participant_list: warn("No data available."); return
    sorted_p = sorted(participant_list, key=lambda x: x["total_score"], reverse=True)
    rows = []
    for rank, p in enumerate(sorted_p, 1):
        rows.append([get_medal(rank), c(C.WHITE+C.BOLD, get_name(p)),
                     c(C.CYAN, str(get_game_score(p))),
                     c(C.YELLOW, str(get_sportsmanship_total(p))),
                     c(C.GREEN+C.BOLD, str(p["total_score"])), p["rounds_played"]])
    headers = [c(C.YELLOW,h) for h in ["Rank","Name","Game Score","Sportsmanship","Total Score","Events Played"]]
    print(tabulate(rows, headers=headers, tablefmt="simple_grid"))

def head_to_head(participant_list, title="Head-to-Head Records"):
    clear_screen()
    banner(title.upper(), C.BG_MAGENTA)
    print()
    if not participant_list: warn("No data available."); return

    for i, p in enumerate(participant_list, 1):
        print(f"  {c(C.CYAN, f'[{i}]')} {get_name(p)}")
    print()

    choice = input(c(C.CYAN, "  Enter number (or 0 to go back): ")).strip()
    if not choice.isdigit() or int(choice) == 0: return
    index = int(choice) - 1
    if index < 0 or index >= len(participant_list): error("Invalid choice."); return

    participant = participant_list[index]
    name        = get_name(participant)
    records     = {}

    for r in participant["rounds"]:
        opp = r.get("opponent", "").strip()
        if not opp: continue
        records.setdefault(opp, {"wins": 0, "losses": 0, "draws": 0})
        if r["result"] in ["w","1st"]:   records[opp]["wins"]   += 1
        elif r["result"] == "l":         records[opp]["losses"] += 1
        else:                            records[opp]["draws"]  += 1

    clear_screen()
    banner(f"HEAD-TO-HEAD: {name.upper()}", C.BG_MAGENTA)
    print()

    if not records: warn(f"No opponent data recorded for {name}."); return

    rows = []
    for opp, rec in records.items():
        w, l, d = rec["wins"], rec["losses"], rec["draws"]
        result_str = c(C.GREEN,"✅ Winning") if w > l else c(C.RED,"❌ Losing") if l > w else c(C.YELLOW,"➖ Even")
        rows.append([c(C.WHITE+C.BOLD, opp), c(C.GREEN,str(w)), c(C.RED,str(l)), c(C.YELLOW,str(d)), result_str])
    headers = [c(C.YELLOW,h) for h in ["Opponent","Wins","Losses","Draws","Overall"]]
    print(tabulate(rows, headers=headers, tablefmt="simple_grid"))

def performance_dashboard(participant_list, event_categories, title="Performance Dashboard"):
    clear_screen()
    banner(title.upper(), C.BG_CYAN)
    print()
    if not participant_list: warn("No data available."); return

    for i, p in enumerate(participant_list, 1):
        print(f"  {c(C.CYAN, f'[{i}]')} {get_name(p)}")
    print()

    choice = input(c(C.CYAN, "  Enter number (or 0 to go back): ")).strip()
    if not choice.isdigit() or int(choice) == 0: return
    index = int(choice) - 1
    if index < 0 or index >= len(participant_list): error("Invalid choice."); return

    p    = participant_list[index]
    name = get_name(p)
    clear_screen()
    banner(f"DASHBOARD: {name.upper()}", C.BG_CYAN)
    print()

    if not p["rounds"]: warn(f"No events recorded for {name} yet."); return

    rows = []
    for i, r in enumerate(p["rounds"], 1):
        pts      = score_mapping.get(r["result"], 0)
        category = r.get("category") or event_categories.get(r["round_name"], "—")
        rows.append([c(C.GREY, str(i)), c(C.WHITE, r["round_name"]),
                     c(category_colour(category), category),
                     c(result_colour(r["result"]), r["result"].upper()),
                     c(C.YELLOW+C.BOLD, str(pts)), r.get("sportsmanship_score", 0)])
    headers = [c(C.YELLOW,h) for h in ["#","Event","Category","Result","Points","Sportsmanship"]]
    print(tabulate(rows, headers=headers, tablefmt="simple_grid"))

    scored   = [(r, score_mapping.get(r["result"],0)) for r in p["rounds"]]
    best     = max(scored, key=lambda x: x[1])
    worst    = min(scored, key=lambda x: x[1])
    game_sc  = get_game_score(p)
    sp_total = get_sportsmanship_total(p)

    print()
    print(f"  🏆 {c(C.YELLOW,'Best Event :')} {c(C.GREEN+C.BOLD, best[0]['round_name'])}  ({best[1]} pts)")
    print(f"  📉 {c(C.YELLOW,'Worst Event:')} {c(C.RED, worst[0]['round_name'])}  ({worst[1]} pts)")
    print()
    print(f"  🎮 {c(C.YELLOW,'Game Score      :')} {c(C.CYAN+C.BOLD, str(game_sc))}")
    print(f"  🤝 {c(C.YELLOW,'Sportsmanship   :')} {c(C.CYAN, str(sp_total))}")
    print(f"  ⭐ {c(C.YELLOW,'Total Score     :')} {c(C.GREEN+C.BOLD, str(p['total_score']))}")
    print(f"  📊 {c(C.YELLOW,'Events Played   :')} {p['rounds_played']}")

def performance_insights(participant_list, event_categories, title="Performance Insights"):
    clear_screen()
    banner(title.upper(), C.BG_YELLOW)
    print()

    active = [p for p in participant_list if p["rounds"]]
    if not active: warn("No data available."); return

    def cat_score(p, cat):
        return sum(score_mapping.get(r["result"],0) for r in p["rounds"]
                   if (r.get("category") or event_categories.get(r["round_name"],"")) == cat)
    def cat_sp(p, cat):
        return sum(r.get("sportsmanship_score",0) for r in p["rounds"]
                   if (r.get("category") or event_categories.get(r["round_name"],"")) == cat)

    best_academic  = max(active, key=lambda p: cat_score(p,"academic") + cat_sp(p,"academic"))
    best_sports    = max(active, key=lambda p: cat_score(p,"sport")    + cat_sp(p,"sport"))
    best_overall   = max(active, key=lambda p: p["total_score"])
    best_spirit    = max(active, key=lambda p: get_sportsmanship_total(p))

    insights = [
        ["🎓 Best Academic", c(C.YELLOW+C.BOLD, get_name(best_academic)),
         cat_score(best_academic,"academic"), cat_sp(best_academic,"academic"),
         cat_score(best_academic,"academic") + cat_sp(best_academic,"academic")],
        ["🏅 Best Sports",   c(C.GREEN+C.BOLD,  get_name(best_sports)),
         cat_score(best_sports,"sport"),    cat_sp(best_sports,"sport"),
         cat_score(best_sports,"sport")    + cat_sp(best_sports,"sport")],
        ["🌟 Best Overall",  c(C.CYAN+C.BOLD,   get_name(best_overall)),
         get_game_score(best_overall), get_sportsmanship_total(best_overall), best_overall["total_score"]],
        ["🤝 Best Spirit",   c(C.MAGENTA+C.BOLD,get_name(best_spirit)),
         get_game_score(best_spirit), get_sportsmanship_total(best_spirit), best_spirit["total_score"]],
    ]
    headers = [c(C.YELLOW,h) for h in ["Award","Name","Game Score","Sportsmanship","Total"]]
    print(tabulate(insights, headers=headers, tablefmt="simple_grid"))

    print(f"\n  {c(C.YELLOW+C.BOLD,'📊 Academic Rankings')}\n")
    ac = sorted([p for p in active if any((r.get("category") or event_categories.get(r["round_name"],""))=="academic" for r in p["rounds"])],
                key=lambda p: cat_score(p,"academic")+cat_sp(p,"academic"), reverse=True)
    rows = [[get_medal(r), c(C.WHITE,get_name(p)), gs, sp, gs+sp]
            for r,(p,gs,sp) in enumerate([(p, cat_score(p,"academic"), cat_sp(p,"academic")) for p in ac],1)]
    print(tabulate(rows, headers=[c(C.YELLOW,h) for h in ["Rank","Name","Game","Sportsmanship","Total"]], tablefmt="simple_grid"))

    print(f"\n  {c(C.GREEN+C.BOLD,'🏃 Sports Rankings')}\n")
    sp_list = sorted([p for p in active if any((r.get("category") or event_categories.get(r["round_name"],""))=="sport" for r in p["rounds"])],
                     key=lambda p: cat_score(p,"sport")+cat_sp(p,"sport"), reverse=True)
    rows = [[get_medal(r), c(C.WHITE,get_name(p)), gs, sp, gs+sp]
            for r,(p,gs,sp) in enumerate([(p, cat_score(p,"sport"), cat_sp(p,"sport")) for p in sp_list],1)]
    print(tabulate(rows, headers=[c(C.YELLOW,h) for h in ["Rank","Name","Game","Sportsmanship","Total"]], tablefmt="simple_grid"))

def main():
    load_data()
    clear_screen()

    # Welcome screen
    print()
    print(c(C.BG_BLUE + C.WHITE + C.BOLD, " " * 70))
    print(c(C.BG_BLUE + C.WHITE + C.BOLD, "        🏆  TOURNAMENT SCORE MANAGEMENT SYSTEM  🏆        ".center(70)))
    print(c(C.BG_BLUE + C.WHITE + C.BOLD, "          Manage Events • Record Scores • View Rankings    ".center(70)))
    print(c(C.BG_BLUE + C.WHITE + C.BOLD, " " * 70))
    print()
    input(c(C.GREY, "  Press Enter to continue..."))

    # Instructions
    clear_screen()
    banner("INSTRUCTIONS", C.BG_CYAN)
    print()
    steps = [
        "Log in with your username and password.",
        "Choose whether to manage events, record scores, or view rankings.",
        "Choose the event type — team or individual.",
        "Choose the number of events — single or multiple.",
        "Select the events being participated in.",
        "Enter the scores and sportsmanship ratings.",
        "View the leaderboard.",
        "Save results when finished."
    ]
    for i, step in enumerate(steps, 1):
        print(f"  {c(C.CYAN+C.BOLD, str(i)+'.')} {step}")
    print()
    divider()
    input(c(C.GREY, "  Press Enter to continue..."))

    # Login
    clear_screen()
    banner("PLEASE LOG IN", C.BG_BLUE)
    print()

    attempts = 0
    user     = None
    while attempts < 3:
        username = input(c(C.CYAN,   "  Username: ")).strip()
        password = input(c(C.YELLOW, "  Password: ")).strip()
        user     = login(username, password, user_db)
        if user:
            break
        attempts += 1
        remaining = 3 - attempts
        error(f"Invalid credentials. {c(C.YELLOW+C.BOLD, str(remaining))} attempt(s) remaining.")
        print()

    if not user:
        error("Too many failed attempts. Exiting.")
        return

    role_col = ROLE_COLOURS.get(user.role, C.WHITE)
    print()
    success(f"Welcome, {c(C.WHITE+C.BOLD, user.username)}!  Logged in as: {c(role_col+C.BOLD, user.role.value)}")
    input(c(C.GREY, "\n  Press Enter to continue..."))

    # Main menu
    main_menu_options = {
        "1": "Manage Teams and Participants",
        "2": "View Events",
        "3": "Standard Leaderboards",
        "4": "Overall Leaderboard",
        "5": "Head-to-Head Records",
        "6": "Performance Dashboard",
        "7": "Performance Insights",
        "8": "View Matchups",
        "9": "Register New User",
        "0": "Exit"
    }

    while True:
        clear_screen()
        print()
        print(c(C.GREY, f"  Logged in as: {c(ROLE_COLOURS.get(user.role,C.WHITE)+C.BOLD, user.username)} ({user.role.value})"))
        print()
        print_menu("MAIN MENU", main_menu_options)
        choice = input(c(C.CYAN, "  Select an option: ")).strip()
        clear_screen()

        if choice == "0":
            banner("GOODBYE! 👋", C.BG_BLUE)
            break

        elif choice == "1":
            if perform_action(user, "manage_events"):
                print_menu("PARTICIPANT TYPE", {"1": "Team Events", "2": "Individual Events"})
                pt = input(c(C.CYAN, "  Choose participant type: ")).strip()
                participant = select_team() if pt == "1" else select_individual() if pt == "2" else None
                if participant is None:
                    if pt not in ["1","2"]: error("Invalid choice.")
                    input(c(C.GREY,"  Press Enter to continue...")); continue

                print_menu("EVENT TYPE", {"1": "Multiple Events (up to 5)", "2": "Single Event"})
                ce = input(c(C.CYAN, "  Choose event type: ")).strip()
                if ce == "1":
                    participant["event_mode"] = "multiple"
                    record_participant_events(participant, team_events if pt=="1" else individual_events, multiple=True)
                elif ce == "2":
                    participant["event_mode"] = "single"
                    record_participant_events(participant, team_events if pt=="1" else individual_events, multiple=False)
                else:
                    error("Invalid choice."); input(c(C.GREY,"  Press Enter...")); continue

                input(c(C.GREY, "\n  Press Enter to view leaderboard..."))
                if pt == "1":
                    team_multiple_leaderboard() if participant["event_mode"]=="multiple" else team_single_leaderboard()
                else:
                    individual_multiple_leaderboard() if participant["event_mode"]=="multiple" else individual_single_leaderboard()

                print()
                input(c(C.GREY, "  Press Enter to continue..."))
                save_choice = input(c(C.CYAN, "  💾 Save results? (y/n): ")).lower()
                if save_choice == "y": save_data()
                reset_choice = input(c(C.CYAN, "  🔄 Reset all data? (y/n): ")).lower()
                if reset_choice == "y": reset_data()
            else:
                error("You don't have permission to manage events.")
                input(c(C.GREY, "  Press Enter to continue..."))

        elif choice == "2":
            if perform_action(user, "view_scores"):
                print_menu("VIEW EVENTS", {"1": "Team Events", "2": "Individual Events"})
                ec = input(c(C.CYAN, "  Select: ")).strip()
                if ec == "1":   view_events(team_events)
                elif ec == "2": view_events(individual_events)
                else:           error("Invalid choice.")
                input(c(C.GREY, "  Press Enter to continue..."))
            else:
                error("You don't have permission to view events.")
                input(c(C.GREY, "  Press Enter to continue..."))

        elif choice == "3":
            if perform_action(user, "view_leaderboard"):
                print_menu("LEADERBOARDS", {
                    "1": "Team — Single Event", "2": "Team — Multiple Events",
                    "3": "Individual — Single Event", "4": "Individual — Multiple Events", "0": "Back"
                })
                lc = input(c(C.CYAN, "  Select leaderboard: ")).strip()
                if lc == "1":   team_single_leaderboard()
                elif lc == "2": team_multiple_leaderboard()
                elif lc == "3": individual_single_leaderboard()
                elif lc == "4": individual_multiple_leaderboard()
                elif lc == "0": continue
                else:           error("Invalid choice.")
                input(c(C.GREY, "  Press Enter to continue..."))
            else:
                error("You don't have permission to view leaderboards.")
                input(c(C.GREY, "  Press Enter to continue..."))

        elif choice == "4":
            if perform_action(user, "view_leaderboard"):
                print_menu("OVERALL LEADERBOARD", {"1": "Teams Overall", "2": "Individuals Overall", "0": "Back"})
                oc = input(c(C.CYAN, "  Select: ")).strip()
                if oc == "1":   overall_leaderboard(teamParticipants, "Teams — Overall Leaderboard")
                elif oc == "2": overall_leaderboard(individualParticipants, "Individuals — Overall Leaderboard")
                input(c(C.GREY, "  Press Enter to continue..."))
            else:
                error("You don't have permission to view the leaderboard.")
                input(c(C.GREY, "  Press Enter to continue..."))

        elif choice == "5":
            if perform_action(user, "view_leaderboard"):
                print_menu("HEAD-TO-HEAD", {"1": "Team Head-to-Head", "2": "Individual Head-to-Head", "0": "Back"})
                hc = input(c(C.CYAN, "  Select: ")).strip()
                if hc == "1":   head_to_head(teamParticipants, "Team Head-to-Head Records")
                elif hc == "2": head_to_head(individualParticipants, "Individual Head-to-Head Records")
                input(c(C.GREY, "  Press Enter to continue..."))
            else:
                error("You don't have permission to view this.")
                input(c(C.GREY, "  Press Enter to continue..."))

        elif choice == "6":
            if perform_action(user, "view_leaderboard"):
                print_menu("PERFORMANCE DASHBOARD", {"1": "Team Dashboard", "2": "Individual Dashboard", "0": "Back"})
                pc = input(c(C.CYAN, "  Select: ")).strip()
                if pc == "1":   performance_dashboard(teamParticipants, TEAM_EVENT_CATEGORIES, "Team Performance Dashboard")
                elif pc == "2": performance_dashboard(individualParticipants, INDIVIDUAL_EVENT_CATEGORIES, "Individual Performance Dashboard")
                input(c(C.GREY, "  Press Enter to continue..."))
            else:
                error("You don't have permission to view this.")
                input(c(C.GREY, "  Press Enter to continue..."))

        elif choice == "7":
            if perform_action(user, "view_leaderboard"):
                print_menu("PERFORMANCE INSIGHTS", {"1": "Team Insights", "2": "Individual Insights", "0": "Back"})
                pic = input(c(C.CYAN, "  Select: ")).strip()
                if pic == "1":   performance_insights(teamParticipants, TEAM_EVENT_CATEGORIES, "Team Performance Insights")
                elif pic == "2": performance_insights(individualParticipants, INDIVIDUAL_EVENT_CATEGORIES, "Individual Performance Insights")
                input(c(C.GREY, "  Press Enter to continue..."))
            else:
                error("You don't have permission to view this.")
                input(c(C.GREY, "  Press Enter to continue..."))

        elif choice == "8":
            if perform_action(user, "view_scores"):
                print_menu("MATCHUPS", {"1": "Team Matchups", "2": "Individual Matchups"})
                mc = input(c(C.CYAN, "  Choose participant type: ")).strip()
                if mc == "1":   display_team_matchups(create_matchups(teamParticipants))
                elif mc == "2": display_individual_matchups(create_matchups(individualParticipants))
                else:           error("Invalid choice.")
                input(c(C.GREY, "  Press Enter to continue..."))
            else:
                error("You don't have permission to view matchups.")
                input(c(C.GREY, "  Press Enter to continue..."))

        elif choice == "9":
            if perform_action(user, "manage_users"):
                register_user(user_db)
            else:
                error("You don't have permission to register new users.")
                input(c(C.GREY, "  Press Enter to continue..."))

        else:
            error("Invalid option. Please try again.")
            input(c(C.GREY, "  Press Enter to continue..."))

if __name__ == "__main__":
    main()