import sqlite3

conn = sqlite3.connect("fireforge.db")
conn.execute("PRAGMA foreign_keys = ON")
cursor = conn.cursor()

cursor.execute("""
CREATE TABLE IF NOT EXISTS machines (
    id TEXT PRIMARY KEY,
    machine_id TEXT NOT NULL,
    machine_type TEXT NOT NULL DEFAULT 'synthetic',
    location TEXT NOT NULL
    )
""")
cursor.execute("""
CREATE TABLE IF NOT EXISTS sensor_readings (
    id TEXT PRIMARY KEY,
    machine_id TEXT NOT NULL,
    temperature TEXT NOT NULL,
    pressure TEXT NOT NULL,
    vibration TEXT NOT NULL,
    rpm TEXT NOT NULL,
    timestamp TEXT NOT NULL
   )
""")
cursor.execute("""
CREATE TABLE IF NOT EXISTS anomalies(
    id TEXT PRIMARY KEY,
    machine_id TEXT NOT NULL,
    severity TEXT NOT NULL,
    details TEXT NOT NULL DEFAULT 'synthetic-idp',
    timestamp TEXT NOT NULL
)
""")
cursor.execute("""
CREATE TABLE IF NOT EXISTS diagnoses (
    id TEXT PRIMARY KEY,
    machine_id TEXT NOT NULL,
    root_cause TEXT NOT NULL,
    recommendation TEXT NOT NULL,
    timestamp TEXT NOT NULL
   )
""")

cursor.execute("PRAGMA foreign_keys")
print(cursor.fetchone())
conn.commit()
conn.close()