from models import Task, Topic, SelectionTarget
from interfaces import ISelectionStrategy


class AnswerNormalizer:
    """Принцип KISS: простая и надёжная нормализация ответа без тяжёлых CAS-парсеров."""

    @staticmethod
    def normalize(raw: str) -> str:
        return raw.strip().lower().replace(" ", "").replace(",", ".")

    @classmethod
    def is_equal(cls, user_answer: str, correct_answer: str) -> bool:
        return cls.normalize(user_answer) == cls.normalize(correct_answer)


class KnowledgeGraphEngine(ISelectionStrategy):
    """Предметная область: лестница сложности и переход по графу знаний (FR-09, FR-10)."""

    MIN_DIFFICULTY = 1
    MAX_DIFFICULTY = 10

    # Принцип DRY: единый метод контроля границ сложности [1..10]
    def _clamp_difficulty(self, value: int) -> int:
        return max(self.MIN_DIFFICULTY, min(self.MAX_DIFFICULTY, value))

    def compute_target(
        self, current_task: Task, current_topic: Topic, is_correct: bool
    ) -> SelectionTarget:
        if is_correct:
            next_diff = self._clamp_difficulty(current_task.difficulty + 1)
            return SelectionTarget(
                topic_id=current_topic.id,
                max_difficulty=next_diff,
                reason=f"Ответ верный: повышаем сложность до {next_diff} в теме «{current_topic.title}»",
            )

        # Спуск по лестнице сложности при ошибке
        lower_diff = self._clamp_difficulty(current_task.difficulty - 2)
        if current_task.difficulty <= 2 and current_topic.parent_topic_id is not None:
            return SelectionTarget(
                topic_id=current_topic.parent_topic_id,
                max_difficulty=3,
                reason="Обнаружен пробел в базовой теме: переходим к пререквизиту из графа знаний",
            )

        return SelectionTarget(
            topic_id=current_topic.id,
            max_difficulty=lower_diff,
            reason=f"Допущена ошибка: спуск по лестнице сложности до {lower_diff}",
        )


class SafeMlSelectionStrategy(ISelectionStrategy):
    """Принцип LSP: расширенная стратегия с откатом к базовой лестнице при сбое ML."""

    def __init__(self, fallback_engine: KnowledgeGraphEngine, ml_available: bool = False):
        self._fallback = fallback_engine
        self._ml_available = ml_available

    def compute_target(
        self, current_task: Task, current_topic: Topic, is_correct: bool
    ) -> SelectionTarget:
        if not self._ml_available:
            return self._fallback.compute_target(current_task, current_topic, is_correct)
        # Имитация ML-корректировки с сохранением контракта SelectionTarget
        base = self._fallback.compute_target(current_task, current_topic, is_correct)
        return SelectionTarget(
            topic_id=base.topic_id,
            max_difficulty=base.max_difficulty,
            reason=f"[ML-прогноз] {base.reason}",
        )
