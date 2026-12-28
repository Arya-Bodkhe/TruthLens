import sqlite3
import os
from datetime import datetime, timezone

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

DB_DIR = os.path.join(BASE_DIR, "instance")
DB_PATH = os.path.join(DB_DIR, "truthlens.db")


def get_connection():
    os.makedirs(DB_DIR, exist_ok=True)
    return sqlite3.connect(DB_PATH)


def initialize_database():

    connection = get_connection()

    connection.execute("""
        CREATE TABLE IF NOT EXISTS predictions (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            article TEXT NOT NULL,
            prediction TEXT NOT NULL,
            confidence REAL,
            created_at TEXT NOT NULL
        )
    """)

    connection.commit()
    connection.close()


def save_prediction(article, prediction, confidence):

    connection = get_connection()

    connection.execute("""
        INSERT INTO predictions
        (article, prediction, confidence, created_at)
        VALUES (?, ?, ?, ?)
    """, (
        article[:300],
        prediction,
        confidence,
        datetime.now(timezone.utc).isoformat()
    ))

    connection.commit()
    connection.close()


def get_prediction_history():

    connection = get_connection()

    connection.row_factory = sqlite3.Row

    cursor = connection.execute("""
        SELECT * FROM predictions
        ORDER BY id DESC
        LIMIT 50
    """)

    history = [dict(row) for row in cursor.fetchall()]

    connection.close()

    return history

def get_prediction_stats():

    connection = get_connection()
    connection.row_factory = sqlite3.Row

    total = connection.execute("""
        SELECT COUNT(*) AS count FROM predictions
    """).fetchone()["count"]

    distribution = connection.execute("""
        SELECT prediction, COUNT(*) AS count
        FROM predictions
        GROUP BY prediction
    """).fetchall()

    daily_activity = connection.execute("""
        SELECT SUBSTR(created_at, 1, 10) AS date,
               COUNT(*) AS count
        FROM predictions
        GROUP BY date
        ORDER BY date DESC
        LIMIT 7
    """).fetchall()

    connection.close()

    return {
        "total": total,
        "distribution": {
            row["prediction"]: row["count"]
            for row in distribution
        },
        "daily_activity": [
            dict(row) for row in reversed(daily_activity)
        ]
    }