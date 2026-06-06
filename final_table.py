from tabulate import tabulate

teams = [
    {
        "rank": 1,
        "name": "Team A",
        "members": "John, Alice, Mike,Kate",
        "sportsmanship" : 3,
        "events": [
            ("Volleyball", 7),
            ("Football", 8),
            ("Chess", 4),
            ("Dodgeball", 5)
        ]
    }
]
headers = ["Rank", "Team", "Members", "Events & Scores", "Sportsmanship","Total"]
table_data = []

for team in teams:
    events_str = "\n".join(f"{i+1}. {name} ({score})" for i, (name, score) in enumerate(team["events"]))
    
    total = sum(score for _, score in team["events"]) + team["sportsmanship"]
    
    table_data.append([  
        team["rank"],
        team["name"],
        team["members"],
        events_str,
        team["sportsmanship"],
        total
    ])
print(tabulate(table_data, headers=headers, tablefmt="simple_grid"))

