import os
import sqlite3
from datetime import datetime
import pandas as pd

DB_PATH = os.path.join("data", "maturity_assessments.db")
CSV_PATH = os.path.join("data", "simulated_data.csv")


def get_connection():
    os.makedirs("data", exist_ok=True)
    return sqlite3.connect(DB_PATH)


def init_db():
    with get_connection() as conn:
        conn.execute(
            """
            CREATE TABLE IF NOT EXISTS assessments (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                department TEXT NOT NULL,
                assessor_name TEXT,
                people_score REAL NOT NULL,
                process_score REAL NOT NULL,
                technology_score REAL NOT NULL,
                overall_score REAL NOT NULL,
                maturity_level TEXT NOT NULL,
                submitted_at TEXT NOT NULL
            )
            """
        )
        conn.commit()

    seed_initial_data()


def seed_initial_data():
    """Load baseline simulated scores once if the database is empty."""
    with get_connection() as conn:
        count = conn.execute("SELECT COUNT(*) FROM assessments").fetchone()[0]
        if count == 0 and os.path.exists(CSV_PATH):
            df = pd.read_csv(CSV_PATH)
            timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
            for _, row in df.iterrows():
                conn.execute(
                    """
                    INSERT INTO assessments (
                        department, assessor_name, people_score, process_score,
                        technology_score, overall_score, maturity_level, submitted_at
                    )
                    VALUES (?, ?, ?, ?, ?, ?, ?, ?)
                    """,
                    (
                        row["department"],
                        "Baseline Simulation",
                        float(row["people_score"]),
                        float(row["process_score"]),
                        float(row["technology_score"]),
                        float(row["overall_score"]),
                        row["maturity_level"],
                        timestamp,
                    ),
                )
            conn.commit()


def save_assessment(department: str, assessor_name: str, scores: dict):
    timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    with get_connection() as conn:
        conn.execute(
            """
            INSERT INTO assessments (
                department, assessor_name, people_score, process_score,
                technology_score, overall_score, maturity_level, submitted_at
            )
            VALUES (?, ?, ?, ?, ?, ?, ?, ?)
            """,
            (
                department,
                assessor_name or "Anonymous",
                scores["people_score"],
                scores["process_score"],
                scores["technology_score"],
                scores["overall_score"],
                scores["maturity_level"],
                timestamp,
            ),
        )
        conn.commit()


def fetch_all_assessments() -> pd.DataFrame:
    with get_connection() as conn:
        return pd.read_sql_query(
            "SELECT * FROM assessments ORDER BY submitted_at DESC, id DESC",
            conn,
        )


def fetch_latest_by_department() -> pd.DataFrame:
    """Returns the most recent assessment per department for dashboard comparisons."""
    df = fetch_all_assessments()
    if df.empty:
        return df
    return df.drop_duplicates(subset=["department"], keep="first").sort_values("department")