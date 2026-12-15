from abc import ABC, abstractmethod
from typing import Optional
from models import Task, Topic, SelectionTarget


# Принцип ISP: разделяем интерфейс чтения задач (для тренажёра ученика)
# и интерфейс записи/управления (для репетитора и админа)
class ITaskReader(ABC):
    @abstractmethod
    def get_task_by_id(self, task_id: str) -> Optional[Task]:
        pass

    @abstractmethod
    def get_topic_by_id(self, topic_id: int) -> Optional[Topic]:
        pass

    @abstractmethod
    def find_adaptive_task(
        self, topic_id: int, max_difficulty: int, exclude_task_id: str
    ) -> Optional[Task]:
        pass


class ITaskWriter(ABC):
    @abstractmethod
    def add_task(self, task: Task) -> None:
        pass


class IAttemptRepository(ABC):
    @abstractmethod
    def save_attempt(
        self, user_id: str, task_id: str, user_answer: str, is_correct: bool, time_sec: int
    ) -> str:
        pass

    @abstractmethod
    def schedule_spaced_repetition(
        self, user_id: str, task_id: str, interval_days: int
    ) -> None:
        pass


# Принцип OCP: интерфейс стратегии подбора позволяет добавлять новые алгоритмы
# (например, ML-прогноз) без изменения кода сервиса
class ISelectionStrategy(ABC):
    @abstractmethod
    def compute_target(self, current_task: Task, current_topic: Topic, is_correct: bool) -> SelectionTarget:
        pass
