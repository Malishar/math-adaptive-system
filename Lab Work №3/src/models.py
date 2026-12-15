from dataclasses import dataclass
from typing import Optional


@dataclass(frozen=True)
class Topic:
    id: int
    title: str
    grade_level: int
    parent_topic_id: Optional[int] = None  # Пререквизит в графе знаний (FR-09)


@dataclass(frozen=True)
class Task:
    id: str
    topic_id: int
    statement_latex: str
    correct_answer: str
    solution_latex: str
    difficulty: int  # От 1 до 10
    source: str


@dataclass(frozen=True)
class SubmitAttemptDTO:
    user_id: str
    task_id: str
    user_answer: str
    time_spent_sec: int


@dataclass(frozen=True)
class SelectionTarget:
    topic_id: int
    max_difficulty: int
    reason: str


@dataclass(frozen=True)
class AttemptResultDTO:
    is_correct: bool
    solution_latex: str
    selection_reason: str
    next_task: Optional[Task]
    topic_completed: bool = False
