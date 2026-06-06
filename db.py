events = {
    "academic" : [ "Debate", "Vocabulary Challenge","Team Science Quiz","Sudoku", "Maths Quiz", "Essay Writing", "Chess", "Geography Quiz", ],
    "sport" : ["Football", "Volleyball", "Tennis", "Table Tennis", "Cricket","Tug-of-war","Relay Races","Sack Race", "Bench Ball","DodgeBall","400m Race", "Frisbee Throw for Distance", "Egg and Spoon Race", "Long Jump"],
}
events = {
    "sports": {
        "team": [],
        "individual": []
    },
    "academic": {
        "team": [],
        "individual": []
    }
}
events["sports"]["team"] = ["Football", "Volleyball", "Cricket", "Tug-of-war", "Relay Rcaces", "Sack Race", "Bench Ball", "DodgeBall"]
events["sports"]["individual"] = ["Tennis", "Table Tennis","400m Race", "Frisbee Throw for Distance", "Egg and Spoon Race", "Long Jump"]
events["academic"]["team"] = ["Debate", "Vocabulary Challenge","Team Science Quiz"]
events["academic"]["individual"] = ["Sudoku", "Maths Quiz", "Essay Writing", "Chess", "Geography Quiz"]

participants ={
    "teamindividuals": [],
    "individualparticipants": []    
}   
teamindividuals = participants["teamindividuals"]
individualparticipants = participants["individualparticipants"]

name = {
    "teamName": "",
    "firstMember": "",
    "secondMember": "",
    "thirdMember": "",
    "fourthMember": "",
    "fifthMember": "",
}
print("Choose the event type:")
print("1. Multiple events.")
print("2.Single events.")
choice=int(input("Please choose the event name type:"))
if choice == "1":
   print("You have selected to manage multiple events")
   from test_table import team_table