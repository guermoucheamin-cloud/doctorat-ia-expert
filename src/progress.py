"""Historique persistant des sessions et diagnostics, via SQLite."""
from __future__ import annotations
import csv
import json
import sqlite3
from pathlib import Path
from typing import Any

class ProgressStore:
    def __init__(self, database: str | Path = "data/progress.db"):
        self.database = str(database)
        if self.database != ":memory:":
            Path(self.database).parent.mkdir(parents=True, exist_ok=True)
        self._initialize()

    def _connect(self):
        connection = sqlite3.connect(self.database)
        connection.row_factory = sqlite3.Row
        return connection

    def _initialize(self):
        with self._connect() as db:
            db.execute("""CREATE TABLE IF NOT EXISTS sessions (
                session_id TEXT PRIMARY KEY, track TEXT NOT NULL,
                started_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
                updated_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
                question_count INTEGER NOT NULL DEFAULT 0,
                correct_count INTEGER NOT NULL DEFAULT 0,
                score REAL NOT NULL DEFAULT 0,
                completed INTEGER NOT NULL DEFAULT 0
            )""")
            db.execute("""CREATE TABLE IF NOT EXISTS answers (
                session_id TEXT NOT NULL, question_id TEXT NOT NULL,
                topic TEXT NOT NULL, difficulty TEXT NOT NULL,
                selected TEXT NOT NULL, expected TEXT NOT NULL,
                correct INTEGER NOT NULL, answered_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
                PRIMARY KEY (session_id, question_id),
                FOREIGN KEY (session_id) REFERENCES sessions(session_id)
            )""")

    def start_session(self, session_id: str, track: str) -> None:
        with self._connect() as db:
            db.execute("INSERT INTO sessions(session_id, track) VALUES (?, ?)",
                       (session_id, track))

    def record_answer(self, session_id: str, answer: dict[str, Any]) -> None:
        with self._connect() as db:
            db.execute("""INSERT INTO answers
                (session_id, question_id, topic, difficulty, selected, expected, correct)
                VALUES (?, ?, ?, ?, ?, ?, ?)""",
                (session_id, answer["id"], answer["topic"], answer["difficulty"],
                 answer["choice"], answer["expected"], int(answer["correct"])))
            db.execute("""UPDATE sessions SET
                question_count=(SELECT COUNT(*) FROM answers WHERE session_id=?),
                correct_count=(SELECT COALESCE(SUM(correct),0) FROM answers WHERE session_id=?),
                score=ROUND(20.0 * (SELECT COALESCE(SUM(correct),0) FROM answers WHERE session_id=?) /
                    MAX(1,(SELECT COUNT(*) FROM answers WHERE session_id=?)), 2),
                updated_at=CURRENT_TIMESTAMP WHERE session_id=?""",
                (session_id, session_id, session_id, session_id, session_id))

    def finish_session(self, session_id: str) -> None:
        with self._connect() as db:
            db.execute("UPDATE sessions SET completed=1, updated_at=CURRENT_TIMESTAMP WHERE session_id=?",
                       (session_id,))

    def sessions(self, limit: int = 50) -> list[dict[str, Any]]:
        with self._connect() as db:
            rows = db.execute("SELECT * FROM sessions ORDER BY started_at DESC LIMIT ?",
                              (limit,)).fetchall()
        return [dict(row) for row in rows]

    def topic_diagnostics(self, track: str | None = None) -> list[dict[str, Any]]:
        query = """SELECT a.topic, COUNT(*) AS total, SUM(a.correct) AS correct,
                   ROUND(1.0 * SUM(a.correct) / COUNT(*), 3) AS accuracy
                   FROM answers a JOIN sessions s ON s.session_id=a.session_id"""
        params: tuple[Any, ...] = ()
        if track:
            query += " WHERE s.track=?"
            params = (track,)
        query += " GROUP BY a.topic ORDER BY accuracy ASC, total DESC"
        with self._connect() as db:
            rows = db.execute(query, params).fetchall()
        return [dict(row) for row in rows]

    def export_json(self, destination: str | Path) -> str:
        payload = {"sessions": self.sessions(limit=100000),
                   "topic_diagnostics": self.topic_diagnostics()}
        path = Path(destination)
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(json.dumps(payload, ensure_ascii=False, indent=2), encoding="utf-8")
        return str(path)

    def export_csv(self, destination: str | Path) -> str:
        rows = []
        with self._connect() as db:
            rows = [dict(row) for row in db.execute(
                """SELECT s.session_id, s.track, s.started_at, s.updated_at,
                   s.question_count, s.correct_count, s.score, s.completed,
                   a.question_id, a.topic, a.difficulty, a.selected, a.expected, a.correct
                   FROM sessions s LEFT JOIN answers a ON a.session_id=s.session_id
                   ORDER BY s.started_at DESC, a.answered_at""").fetchall()]
        path = Path(destination)
        path.parent.mkdir(parents=True, exist_ok=True)
        columns = ["session_id","track","started_at","updated_at","question_count",
                   "correct_count","score","completed","question_id","topic","difficulty",
                   "selected","expected","correct"]
        with path.open("w", newline="", encoding="utf-8-sig") as stream:
            writer = csv.DictWriter(stream, fieldnames=columns)
            writer.writeheader()
            writer.writerows(rows)
        return str(path)
