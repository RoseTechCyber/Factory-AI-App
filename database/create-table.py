import sqlite3

conn = sqlite3.connect("tireforge.db")
conn.execute("PRAGMA foreign_keys = ON")
cursor = conn.cursor()

cursor.execute("""
CREATE TABLE IF NOT EXISTS machines (
    id INTEGER PRIMARY KEY AUTOINCREMENT NOT NULL,
    machine_id TEXT NOT NULL,
    machine_type TEXT NOT NULL DEFAULT 'synthetic',
    location TEXT NOT NULL
 )
 """)
cursor.execute(""" INSERT INTO machines (machine_id, machine_type, location)
VALUES
('MX-001', 'Mixer', 'Plant-A'),
('EX-002', 'Extruder', 'Plant-A'),
('CP-003', 'Curing Press', 'Plant-B'),
('CU-004', 'Cooling Unit', 'Plant-B'),
('IS-005', 'Inspection Station', 'Plant-C')
""")

cursor.execute("""
CREATE TABLE IF NOT EXISTS sensor_readings (
   id INTEGER PRIMARY KEY AUTOINCREMENT NOT NULL,
    machine_id TEXT NOT NULL,
    temperature TEXT NOT NULL,
    pressure TEXT NOT NULL,
    vibration TEXT NOT NULL,
    rpm TEXT NOT NULL,
    timestamp TEXT NOT NULL
   )
""")
cursor.execute(""" INSERT INTO sensor_readings
(machine_id, temperature, pressure, vibration, rpm, timestamp)
VALUES

-- Healthy Machines

('MX-001', 85, 55, 2.1, 3500, CURRENT_TIMESTAMP),
('EX-002', 120, 60, 3.0, 3200, CURRENT_TIMESTAMP),
('CP-003', 145, 72, 2.7, 2800, CURRENT_TIMESTAMP),
('CU-004', 26, 35, 1.2, 1200, CURRENT_TIMESTAMP),
('IS-005', 32, 28, 1.8, 1500, CURRENT_TIMESTAMP),

-- Warning Zone

('MX-001', 115, 65, 4.8, 4300, CURRENT_TIMESTAMP),
('EX-002', 170, 75, 5.5, 4100, CURRENT_TIMESTAMP),
('CP-003', 190, 82, 4.3, 3300, CURRENT_TIMESTAMP),
('CU-004', 38, 42, 3.9, 1700, CURRENT_TIMESTAMP),

-- Critical

('MX-001', 135, 80, 8.2, 4900, CURRENT_TIMESTAMP),
('EX-002', 210, 92, 9.0, 4700, CURRENT_TIMESTAMP),
('CP-003', 235, 100, 8.0, 4200, CURRENT_TIMESTAMP),
('CU-004', 55, 65, 7.5, 2000, CURRENT_TIMESTAMP),
('IS-005', 48, 55, 9.2, 2600, CURRENT_TIMESTAMP),

-- Additional Test Cases

('MX-001', 125, 68, 6.3, 4500, CURRENT_TIMESTAMP),
('EX-002', 185, 84, 7.2, 4300, CURRENT_TIMESTAMP),
('CP-003', 205, 88, 6.9, 3900, CURRENT_TIMESTAMP),
('CU-004', 45, 50, 5.5, 1800, CURRENT_TIMESTAMP),
('IS-005', 36, 35, 4.0, 1600, CURRENT_TIMESTAMP)
""")

cursor.execute("""
CREATE TABLE IF NOT EXISTS anomalies(
    id INTEGER PRIMARY KEY AUTOINCREMENT NOT NULL,
    machine_id TEXT NOT NULL,
    severity TEXT NOT NULL,
    details TEXT NOT NULL DEFAULT 'synthetic-idp',
    timestamp TEXT NOT NULL
)
""")

cursor.execute(""" INSERT INTO anomalies
(machine_id, severity, details, timestamp)
VALUES

(
'MX-001',
'critical',
'High temperature and excessive vibration detected',
CURRENT_TIMESTAMP
),

(
'EX-002',
'warning',
'Temperature trending above operating range',
CURRENT_TIMESTAMP
),

(
'CP-003',
'critical',
'Pressure spike and thermal instability',
CURRENT_TIMESTAMP
),

(
'IS-005',
'warning',
'Vibration fluctuations exceeding baseline',
CURRENT_TIMESTAMP
)
""")
cursor.execute("""
CREATE TABLE IF NOT EXISTS diagnoses (
    id INTEGER PRIMARY KEY AUTOINCREMENT NOT NULL,
    machine_id TEXT NOT NULL,
    root_cause TEXT NOT NULL,
    recommendation TEXT NOT NULL,
    timestamp TEXT NOT NULL
   )
""")
cursor.execute(""" INSERT INTO diagnoses
(machine_id, root_cause, recommendation, timestamp)
VALUES

(
'MX-001',
'Bearing wear likely',
'Inspect bearings and lubrication system immediately',
CURRENT_TIMESTAMP
),

(
'EX-002',
'Cooling inefficiency',
'Check cooling ducts and airflow restrictions',
CURRENT_TIMESTAMP
),

(
'CP-003',
'Hydraulic pressure instability',
'Inspect hydraulic lines and pressure regulators',
CURRENT_TIMESTAMP
),

(
'IS-005',
'Sensor mounting looseness',
'Recalibrate and secure vibration sensors',
CURRENT_TIMESTAMP
)
""")

cursor.execute("PRAGMA foreign_keys")
print(cursor.fetchone())
conn.commit()
conn.close()
