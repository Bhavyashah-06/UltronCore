"""One-time approval ledger. This module deliberately does not execute actions."""

from __future__ import annotations

import sqlite3
import uuid
from datetime import datetime, timezone


class ApprovalStore:
    def __init__(self, database_path: str):
        self.database_path = database_path
        with sqlite3.connect(database_path) as connection:
            connection.execute(
                """
                CREATE TABLE IF NOT EXISTS approvals (
                    id TEXT PRIMARY KEY,
                    action TEXT NOT NULL,
                    description TEXT NOT NULL,
                    status TEXT NOT NULL CHECK(status IN ('pending', 'approved', 'rejected')),
                    created_at TEXT NOT NULL,
                    decided_at TEXT
                )
                """
            )

    def create(self, action: str, description: str) -> dict[str, str]:
        if not action.strip() or not description.strip():
            raise ValueError("Action and description are required.")
        approval_id = str(uuid.uuid4())
        created_at = datetime.now(timezone.utc).isoformat()
        with sqlite3.connect(self.database_path) as connection:
            connection.execute(
                "INSERT INTO approvals(id, action, description, status, created_at) "
                "VALUES (?, ?, ?, 'pending', ?)",
                (approval_id, action.strip(), description.strip(), created_at),
            )
        return {
            "id": approval_id,
            "action": action.strip(),
            "description": description.strip(),
            "status": "pending",
            "created_at": created_at,
        }

    def decide(self, approval_id: str, decision: str) -> dict[str, str]:
        if decision not in {"approved", "rejected"}:
            raise ValueError("Decision must be approved or rejected.")
        decided_at = datetime.now(timezone.utc).isoformat()
        with sqlite3.connect(self.database_path) as connection:
            cursor = connection.execute(
                "UPDATE approvals SET status = ?, decided_at = ? "
                "WHERE id = ? AND status = 'pending'",
                (decision, decided_at, approval_id),
            )
            if cursor.rowcount != 1:
                raise ValueError("Approval not found or it has already been decided.")
            row = connection.execute(
                "SELECT id, action, description, status, created_at, decided_at "
                "FROM approvals WHERE id = ?",
                (approval_id,),
            ).fetchone()
        return dict(zip(
            ("id", "action", "description", "status", "created_at", "decided_at"), row
        ))
