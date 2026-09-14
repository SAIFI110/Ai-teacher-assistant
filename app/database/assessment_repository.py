"""Durable storage for assessments and their revisions."""

import json
import sqlite3
import uuid
from datetime import datetime, timezone
from pathlib import Path

from app.config import Settings


class AssessmentRepository:
    """Persist assessments independently from transient graph checkpoints."""

    def __init__(self, database_path: Path | None = None):
        self.database_path = database_path or (
            Settings.DATABASE_DIR / "assessment_history.db"
        )
        self._create_table()

    def _connect(self) -> sqlite3.Connection:
        connection = sqlite3.connect(self.database_path)
        connection.row_factory = sqlite3.Row
        return connection

    def _create_table(self) -> None:
        with self._connect() as connection:
            connection.execute(
                """
                CREATE TABLE IF NOT EXISTS assessments (
                    assessment_id TEXT PRIMARY KEY,
                    teacher_id TEXT NOT NULL,
                    parent_assessment_id TEXT,
                    version INTEGER NOT NULL,
                    created_at TEXT NOT NULL,
                    original_request TEXT NOT NULL,
                    revision_request TEXT,
                    assessment_type TEXT,
                    difficulty TEXT,
                    topic TEXT,
                    domain TEXT,
                    subdomain TEXT,
                    learning_outcomes_json TEXT NOT NULL,
                    context TEXT NOT NULL,
                    assessment_json TEXT NOT NULL
                )
                """
            )
            connection.execute(
                """
                CREATE INDEX IF NOT EXISTS idx_assessments_teacher_created
                ON assessments (teacher_id, created_at DESC)
                """
            )

    def save_assessment(
        self,
        *,
        teacher_id: str,
        original_request: str,
        revision_request: str | None,
        assessment_type: str | None,
        difficulty: str | None,
        topic: str | None,
        domain: str | None,
        subdomain: str | None,
        learning_outcomes: list[str],
        context: str,
        assessment: dict,
        parent_assessment_id: str | None = None,
    ) -> dict:
        """Save an assessment and return its immutable record metadata."""

        parent = (
            self.get_assessment(parent_assessment_id)
            if parent_assessment_id
            else None
        )
        version = (parent["version"] + 1) if parent else 1
        assessment_id = str(uuid.uuid4())
        created_at = datetime.now(timezone.utc).isoformat()

        with self._connect() as connection:
            connection.execute(
                """
                INSERT INTO assessments (
                    assessment_id, teacher_id, parent_assessment_id, version,
                    created_at, original_request, revision_request,
                    assessment_type, difficulty, topic, domain, subdomain,
                    learning_outcomes_json, context, assessment_json
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                """,
                (
                    assessment_id,
                    teacher_id,
                    parent_assessment_id,
                    version,
                    created_at,
                    original_request,
                    revision_request,
                    assessment_type,
                    difficulty,
                    topic,
                    domain,
                    subdomain,
                    json.dumps(learning_outcomes),
                    context,
                    json.dumps(assessment),
                ),
            )

        return self.get_assessment(assessment_id)

    def get_assessment(self, assessment_id: str) -> dict | None:
        with self._connect() as connection:
            row = connection.execute(
                "SELECT * FROM assessments WHERE assessment_id = ?",
                (assessment_id,),
            ).fetchone()
        return self._deserialize(row)

    def get_latest_assessment(self, teacher_id: str) -> dict | None:
        with self._connect() as connection:
            row = connection.execute(
                """
                SELECT * FROM assessments
                WHERE teacher_id = ?
                ORDER BY created_at DESC
                LIMIT 1
                """,
                (teacher_id,),
            ).fetchone()
        return self._deserialize(row)

    @staticmethod
    def _deserialize(row: sqlite3.Row | None) -> dict | None:
        if row is None:
            return None

        assessment = dict(row)
        assessment["learning_outcomes"] = json.loads(
            assessment.pop("learning_outcomes_json")
        )
        assessment["assessment"] = json.loads(
            assessment.pop("assessment_json")
        )
        return assessment


assessment_repository = AssessmentRepository()
