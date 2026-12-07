# evaluations/rebuild_evaluation_cases.py
import sqlite3

from tools.thresholds import check_thresholds


DB_PATH = "database/tireforge.db"

# Two cases per severity for each machine.
# Each reading is checked against the authoritative thresholds
# before it is inserted into the evaluation database.

CASES = [
    # MX-001 — Mixer
    ("MX-001", 75, 3, 2, 50, "healthy"),
    ("MX-001", 80, 3.5, 2.5, 55, "healthy"),
    ("MX-001", 95, 3, 2, 50, "warning"),
    ("MX-001", 75, 5, 2, 50, "warning"),
    ("MX-001", 95, 5, 2, 50, "critical"),
    ("MX-001", 95, 3, 5, 70, "critical"),

    # EX-002 — Extruder
    ("EX-002", 12.5, 12.5, 1.5, 30, "healthy"),
    ("EX-002", 13, 14, 2, 35, "healthy"),
    ("EX-002", 16, 12.5, 1.5, 30, "warning"),
    ("EX-002", 12.5, 16, 1.5, 30, "warning"),
    ("EX-002", 16, 16, 1.5, 30, "critical"),
    ("EX-002", 12.5, 16, 4, 45, "critical"),

    # CP-003 — Curing Press
    ("CP-003", 160, 14, 1.5, 0, "healthy"),
    ("CP-003", 170, 15, 2, 0, "healthy"),
    ("CP-003", 185, 14, 1.5, 0, "warning"),
    ("CP-003", 160, 17, 1.5, 0, "warning"),
    ("CP-003", 185, 17, 1.5, 0, "critical"),
    ("CP-003", 160, 17, 4, 0, "critical"),

    # CU-004 — Cooling Unit
    ("CU-004", 32.5, 1.15, 1, 115, "healthy"),
    ("CU-004", 35, 1.2, 1.5, 120, "healthy"),
    ("CU-004", 50, 1.15, 1, 115, "warning"),
    ("CU-004", 32.5, 2, 1, 115, "warning"),
    ("CU-004", 50, 2, 1, 115, "critical"),
    ("CU-004", 32.5, 2, 3, 160, "critical"),

    # IS-005 — Inspection Station
    ("IS-005", 24, 1, 2, 1800, "healthy"),
    ("IS-005", 25, 1.1, 2.5, 2000, "healthy"),
    ("IS-005", 32, 1, 2, 1800, "warning"),
    ("IS-005", 24, 1.5, 2, 1800, "warning"),
    ("IS-005", 32, 1.5, 2, 1800, "critical"),
    ("IS-005", 24, 1.5, 5, 2300, "critical"),
]


def rebuild():
    conn = sqlite3.connect(DB_PATH)

    try:
        cursor = conn.cursor()

        # Validate all cases before modifying the database.
        for case in CASES:
            machine_id, temp, pressure, vibration, rpm, expected = case

            anomalies = check_thresholds(
                machine_id,
                {
                    "temperature": temp,
                    "pressure": pressure,
                    "vibration": vibration,
                    "rpm": rpm,
                },
            )

            actual = (
                "healthy" if len(anomalies) == 0
                else "warning" if len(anomalies) == 1
                else "critical"
            )

            if actual != expected:
                raise ValueError(
                    f"Validation failed for {machine_id}: "
                    f"expected {expected}, got {actual}. "
                    f"Anomalies: {anomalies}"
                )

        # Replace evaluation cases only.
        cursor.execute("DELETE FROM evaluation_cases")

        cursor.executemany(
            """
            INSERT INTO evaluation_cases
            (
                machine_id,
                temperature,
                pressure,
                vibration,
                rpm,
                expected_severity,
                expected_root_cause
            )
            VALUES (?, ?, ?, ?, ?, ?, ?)
            """,
            [
                (
                    machine_id,
                    temp,
                    pressure,
                    vibration,
                    rpm,
                    severity,
                    "Threshold-based evaluation case",
                )
                for (
                    machine_id,
                    temp,
                    pressure,
                    vibration,
                    rpm,
                    severity,
                ) in CASES
            ],
        )

        conn.commit()

        print("Evaluation dataset rebuilt successfully.")
        print(f"Total cases: {len(CASES)}")

        print(
            cursor.execute(
                """
                SELECT expected_severity, COUNT(*)
                FROM evaluation_cases
                GROUP BY expected_severity
                ORDER BY expected_severity
                """
            ).fetchall()
        )

    except Exception:
        conn.rollback()
        raise

    finally:
        conn.close()


if __name__ == "__main__":
    rebuild()
