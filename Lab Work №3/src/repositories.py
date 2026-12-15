from typing import Dict, List, Optional
from models import Task, Topic
from interfaces import ITaskReader, ITaskWriter, IAttemptRepository


class InMemoryTaskRepository(ITaskReader, ITaskWriter):
    """Хранилище банка задач и графа тем."""

    def __init__(self) -> None:
        self._topics: Dict[int, Topic] = {
            1: Topic(id=1, title="Линейные уравнения (7 класс)", grade_level=7, parent_topic_id=None),
            2: Topic(id=2, title="Квадратные уравнения (8 класс)", grade_level=8, parent_topic_id=1),
        }
        self._tasks: Dict[str, Task] = {
            "t-101": Task(
                id="t-101",
                topic_id=1,
                statement_latex=r"Решите уравнение: $2x - 6 = 0$",
                correct_answer="3",
                solution_latex=r"$2x = 6 \Rightarrow x = 3$",
                difficulty=2,
                source="ФИПИ",
            ),
            "t-201": Task(
                id="t-201",
                topic_id=2,
                statement_latex=r"Найдите больший корень: $x^2 - 5x + 6 = 0$",
                correct_answer="3",
                solution_latex=r"$D = 25 - 24 = 1; x_1 = 2, x_2 = 3$",
                difficulty=2,
                source="ФИПИ",
            ),
            "t-202": Task(
                id="t-202",
                topic_id=2,
                statement_latex=r"Решите уравнение: $2x^2 - 7x + 3 = 0$ (в ответе укажите меньший корень)",
                correct_answer="0.5",
                solution_latex=r"$D = 49 - 24 = 25; x_1 = 0.5, x_2 = 3$",
                difficulty=3,
                source="Ларин",
            ),
        }

    def get_task_by_id(self, task_id: str) -> Optional[Task]:
        return self._tasks.get(task_id)

    def get_topic_by_id(self, topic_id: int) -> Optional[Topic]:
        return self._topics.get(topic_id)

    def find_adaptive_task(
        self, topic_id: int, max_difficulty: int, exclude_task_id: str
    ) -> Optional[Task]:
        candidates = [
            t for t in self._tasks.values()
            if t.topic_id == topic_id and t.difficulty <= max_difficulty and t.id != exclude_task_id
        ]
        return candidates[0] if candidates else None

    def add_task(self, task: Task) -> None:
        self._tasks[task.id] = task


class InMemoryAttemptRepository(IAttemptRepository):
    """Хранилище истории попыток и очереди интервального повторения."""

    def __init__(self) -> None:
        self.attempts: List[dict] = []
        self.review_queue: List[dict] = []

    def save_attempt(
        self, user_id: str, task_id: str, user_answer: str, is_correct: bool, time_sec: int
    ) -> str:
        attempt_id = f"att-{len(self.attempts) + 1}"
        self.attempts.append({
            "id": attempt_id,
            "user_id": user_id,
            "task_id": task_id,
            "user_answer": user_answer,
            "is_correct": is_correct,
            "time_sec": time_sec,
        })
        return attempt_id

    def schedule_spaced_repetition(
        self, user_id: str, task_id: str, interval_days: int
    ) -> None:
        self.review_queue.append({
            "user_id": user_id,
            "task_id": task_id,
            "interval_days": interval_days,
        })
