import sqlite3

conn = sqlite3.connect("parking.db")
cursor = conn.cursor()

cursor.execute("""
CREATE TABLE IF NOT EXISTS parking (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    vehicle_no TEXT NOT NULL UNIQUE,
    vehicle_type TEXT NOT NULL,
    slot TEXT NOT NULL UNIQUE,
    status TEXT NOT NULL
)
""")

conn.commit()
conn.close()

print("Database Created Successfully")