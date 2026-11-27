"""Unit tests for StudyBalance data models (no production DB or Ollama)."""
from datetime import datetime, timezone

from sqlalchemy import create_engine, select
from sqlalchemy.orm import Session

from backend.database import Base
from backend.models import DifficultyLevel, PriorityLevel, Subject, Task, TaskType, User


def test_task_enums():
    assert TaskType.homework.value == "homework"
    assert DifficultyLevel.medium.value == "medium"
    assert PriorityLevel.high.value == "high"


def test_user_subject_and_task_relationships():
    engine = create_engine("sqlite+pysqlite:///:memory:")
    Base.metadata.create_all(engine)
    with Session(engine) as session:
        user = User(username="student", email="student@example.org", hashed_password="test-hash")
        session.add(user)
        session.flush()
        subject = Subject(name="Математика", color="#4A90D9", user_id=user.id)
        session.add(subject)
        session.flush()
        task = Task(
            title="Подготовка к контрольной",
            deadline=datetime(2026, 12, 1, tzinfo=timezone.utc),
            estimated_hours=2.5,
            user_id=user.id,
            subject_id=subject.id,
        )
        session.add(task)
        session.commit()
        saved = session.scalar(select(Task).where(Task.title == "Подготовка к контрольной"))
        assert saved is not None
        assert saved.owner.username == "student"
        assert saved.subject.name == "Математика"
        assert saved.estimated_hours == 2.5
    engine.dispose()
