#Define the scoring system
score_mapping = {
    "Win": 10,
    "Loss": 0,
    "Draw": 5,
    "1st Place": 10,
    "2nd Place": 5,
    "3rd Place": 3
}

# Access the data dictionary to get the score for a specific outcome
team_1 = {
    "team_name": "Team A",
    "team_members": ["A", "B", "C", "D", "E"],
    "total_score": 0,  # Total score of the team
    "rounds_played": 0,  # Number of rounds played by the team
    "rounds": [
        {"round_name": "ScienceQuiz", "result": "2nd Place", "opponent": "None"},
        {"round_name": "Football",  "result": "Draw", "opponent": "Team B"},
        {"round_name": "Volleyball",  "result": "Draw", "opponent": "Team B"},
        {"round_name": "Basketball", "result": "Win", "opponent": "Team B"},
        {"round_name": "Tennis", "result": "Draw", "opponent": "Team B"}
    ]
}

team_1["total_score"] = (
    score_mapping[team_1["rounds"][0]["result"]] +score_mapping[team_1["rounds"][1]["result"]] +score_mapping[team_1["rounds"][2]["result"]] +score_mapping[team_1["rounds"][3]["result"]] +score_mapping[team_1["rounds"][4]["result"]]
)

print(team_1["total_score"])