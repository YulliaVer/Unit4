import sqlite3

def init_db():
    conn = sqlite3.connect("events.db")
    cursor = conn.cursor()

    cursor.execute("""
    CREATE TABLE IF NOT EXISTS events (
        id INTEGER PRIMARY KEY,
        name TEXT,
        event_type TEXT
    )
    """)

    cursor.execute("DELETE FROM events")

    cursor.execute("INSERT INTO events (name, event_type) VALUES (?, ?)", ("Football", "Sport"))
    cursor.execute("INSERT INTO events (name, event_type) VALUES (?, ?)", ("Quiz", "Academic"))
    cursor.execute("INSERT INTO events (name, event_type) VALUES (?, ?)", ("Chess", "Strategy"))
    cursor.execute("INSERT INTO events (name, event_type) VALUES (?, ?)", ("Volleyball", "Sport"))
    cursor.execute("INSERT INTO events (name, event_type) VALUES (?, ?)", ("Tennis", "Sport"))


    conn.commit()
    conn.close()

init_db()


from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

app = FastAPI()

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

@app.get("/event/{event_name}")
def get_event(event_name: str):
    conn = sqlite3.connect("events.db")
    cursor = conn.cursor()

    cursor.execute(
        "SELECT name, event_type FROM events WHERE name = ?",
        (event_name,)
    )

    result = cursor.fetchone()
    conn.close()

    if result:
        return {"name": result[0], "type": result[1]}
    else:
        return {"error": "Event not found"}

