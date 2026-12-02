import sqlite3
from pathlib import Path

DB_PATH = Path(__file__).with_name("study_progress.db")


def initialize_database():
    with sqlite3.connect(DB_PATH) as connection:
        connection.execute("""CREATE TABLE IF NOT EXISTS quiz_results (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            topic TEXT NOT NULL,
            score INTEGER NOT NULL CHECK (score >= 0),
            total_questions INTEGER NOT NULL CHECK (total_questions > 0),
            topics_to_review TEXT NOT NULL DEFAULT '',
            created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
        )""")


def save_quiz_result(topic: str, score: int, total_questions: int, topics_to_review: str = ""):
    if not topic.strip():
        raise ValueError("Topic cannot be empty.")
    if total_questions <= 0 or not 0 <= score <= total_questions:
        raise ValueError("Score must be between zero and total_questions.")
    with sqlite3.connect(DB_PATH) as connection:
        connection.execute(
            "INSERT INTO quiz_results (topic, score, total_questions, topics_to_review) VALUES (?, ?, ?, ?)",
            (topic.strip(), score, total_questions, topics_to_review.strip()),
        )


def get_quiz_results(limit: int = 20):
    with sqlite3.connect(DB_PATH) as connection:
        return connection.execute(
            "SELECT topic, score, total_questions, topics_to_review, created_at FROM quiz_results ORDER BY id DESC LIMIT ?",
            (max(1, min(int(limit), 100)),),
        ).fetchall()


initialize_database()
