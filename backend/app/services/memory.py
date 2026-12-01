"""SQLite persistence for strategy sessions, checkpoints, and chat history."""

import json
import sqlite3
import threading
from contextlib import closing, contextmanager
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Iterator, Optional

from app.schemas.chat import ChatMessage, SessionSummary
from app.schemas.strategy import StrategySessionResponse


def _utc_now() -> str:
    return datetime.now(timezone.utc).isoformat()


class SessionMemoryStore:
    """Thread-safe SQLite store for multi-agent sessions and follow-up chat history."""

    def __init__(self, db_path: str) -> None:
        self.db_path = Path(db_path)
        self.db_path.parent.mkdir(parents=True, exist_ok=True)
        self._lock = threading.Lock()
        self._init_db()

    @contextmanager
    def _connect(self) -> Iterator[sqlite3.Connection]:
        conn = sqlite3.connect(str(self.db_path), check_same_thread=False)
        conn.row_factory = sqlite3.Row
        conn.execute("PRAGMA foreign_keys = ON;")
        try:
            yield conn
        finally:
            conn.close()

    def _init_db(self) -> None:
        with self._lock, self._connect() as conn:
            conn.execute(
                """
                CREATE TABLE IF NOT EXISTS sessions (
                    session_id TEXT PRIMARY KEY,
                    idea TEXT NOT NULL,
                    target_market TEXT,
                    initial_budget_usd REAL,
                    status TEXT NOT NULL,
                    mode TEXT NOT NULL DEFAULT 'gemini',
                    state_json TEXT NOT NULL,
                    created_at TEXT NOT NULL,
                    updated_at TEXT NOT NULL
                );
                """
            )
            conn.execute(
                """
                CREATE TABLE IF NOT EXISTS chat_messages (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    session_id TEXT NOT NULL,
                    role TEXT NOT NULL,
                    content TEXT NOT NULL,
                    created_at TEXT NOT NULL,
                    FOREIGN KEY (session_id) REFERENCES sessions(session_id) ON DELETE CASCADE
                );
                """
            )
            conn.commit()

    def create_session(
        self,
        session_id: str,
        idea: str,
        target_market: Optional[str],
        initial_budget_usd: Optional[float],
        mode: str,
    ) -> StrategySessionResponse:
        now = _utc_now()
        initial_payload: dict[str, Any] = {
            "session_id": session_id,
            "status": "running",
            "idea": idea,
            "target_market": target_market,
            "initial_budget_usd": initial_budget_usd,
            "created_at": now,
            "updated_at": now,
            "mode": mode,
            "execution_logs": [],
        }
        with self._lock, self._connect() as conn:
            conn.execute(
                """
                INSERT INTO sessions (
                    session_id, idea, target_market, initial_budget_usd,
                    status, mode, state_json, created_at, updated_at
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
                """,
                (
                    session_id,
                    idea,
                    target_market,
                    initial_budget_usd,
                    "running",
                    mode,
                    json.dumps(initial_payload),
                    now,
                    now,
                ),
            )
            conn.commit()
        return StrategySessionResponse(**initial_payload)

    def update_session_state(self, session: StrategySessionResponse) -> StrategySessionResponse:
        now = _utc_now()
        session.updated_at = now
        payload_json = session.model_dump_json()
        with self._lock, self._connect() as conn:
            conn.execute(
                """
                UPDATE sessions
                SET status = ?, mode = ?, state_json = ?, updated_at = ?
                WHERE session_id = ?
                """,
                (session.status, session.mode, payload_json, now, session.session_id),
            )
            conn.commit()
        return session

    def get_session(self, session_id: str) -> Optional[StrategySessionResponse]:
        with self._lock, self._connect() as conn:
            row = conn.execute(
                "SELECT state_json FROM sessions WHERE session_id = ?",
                (session_id,),
            ).fetchone()
        if not row:
            return None
        return StrategySessionResponse.model_validate_json(row["state_json"])

    def list_sessions(self, limit: int = 50) -> list[SessionSummary]:
        with self._lock, self._connect() as conn:
            rows = conn.execute(
                """
                SELECT session_id, idea, status, state_json, created_at, updated_at
                FROM sessions
                ORDER BY updated_at DESC
                LIMIT ?
                """,
                (limit,),
            ).fetchall()

        summaries: list[SessionSummary] = []
        for row in rows:
            data = json.loads(row["state_json"])
            validation = data.get("idea_validation") or {}
            startup_name = validation.get("startup_name") or "Untitled Startup"
            feasibility_score = validation.get("feasibility_score")
            idea_text = row["idea"].strip()
            preview = idea_text[:110] + ("..." if len(idea_text) > 110 else "")
            summaries.append(
                SessionSummary(
                    session_id=row["session_id"],
                    startup_name=startup_name,
                    idea_preview=preview,
                    status=row["status"],
                    feasibility_score=feasibility_score,
                    created_at=row["created_at"],
                    updated_at=row["updated_at"],
                )
            )
        return summaries

    def delete_session(self, session_id: str) -> bool:
        with self._lock, self._connect() as conn:
            cursor = conn.execute(
                "DELETE FROM sessions WHERE session_id = ?",
                (session_id,),
            )
            conn.commit()
            return cursor.rowcount > 0

    def add_chat_message(self, session_id: str, role: str, content: str) -> ChatMessage:
        now = _utc_now()
        with self._lock, self._connect() as conn:
            cursor = conn.execute(
                """
                INSERT INTO chat_messages (session_id, role, content, created_at)
                VALUES (?, ?, ?, ?)
                """,
                (session_id, role, content, now),
            )
            conn.commit()
            msg_id = int(cursor.lastrowid)
        return ChatMessage(
            id=msg_id,
            session_id=session_id,
            role=role,  # type: ignore[arg-type]
            content=content,
            created_at=now,
        )

    def get_chat_messages(self, session_id: str) -> list[ChatMessage]:
        with self._lock, self._connect() as conn:
            rows = conn.execute(
                """
                SELECT id, session_id, role, content, created_at
                FROM chat_messages
                WHERE session_id = ?
                ORDER BY id ASC
                """,
                (session_id,),
            ).fetchall()
        return [
            ChatMessage(
                id=row["id"],
                session_id=row["session_id"],
                role=row["role"],
                content=row["content"],
                created_at=row["created_at"],
            )
            for row in rows
        ]
