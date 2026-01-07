import sqlite3
import json
import os

class Memory:
    def __init__(self, db_path: str = "C:/xampp/htdocs/AI/logs/memory.db"):
        self.db_path = db_path
        self._init_db()

    def _init_db(self):
        os.makedirs(os.path.dirname(self.db_path), exist_ok=True)
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS interactions (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                timestamp DATETIME DEFAULT CURRENT_TIMESTAMP,
                user_input TEXT,
                plan TEXT,
                results TEXT
            )
        """)
        conn.commit()
        conn.close()

    def log_interaction(self, user_input: str, full_state: dict, status: str):
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        cursor.execute(
            "INSERT INTO interactions (user_input, plan, results) VALUES (?, ?, ?)",
            (user_input, json.dumps(full_state), status)
        )
        conn.commit()
        conn.close()

    def find_similar(self, user_input: str, limit: int = 3):
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        words = user_input.split()[:2]
        if not words: return []
        query = " OR ".join(["user_input LIKE ?" for _ in words])
        params = [f"%{word}%" for word in words]
        cursor.execute(f"SELECT user_input, plan FROM interactions WHERE {query} ORDER BY id DESC LIMIT ?", (*params, limit))
        rows = cursor.fetchall()
        conn.close()
        return rows
