from models import SubmitAttemptDTO, AttemptResultDTO
from interfaces import ITaskReader, IAttemptRepository, ISelectionStrategy
from domain import AnswerNormalizer


class AdaptiveSelectionService:
    """
    Принцип SRP: отвечает только за сценарий проверки ответа и подбора следующей задачи.
    Принцип DIP: зависит от абстракций ITaskReader, IAttemptRepository, ISelectionStrategy.
    Принцип YAGNI: не содержит лишней логики (генерации PDF, OCR почерка, TTS).
    """

    def __init__(
        self,
        task_reader: ITaskReader,
        attempt_repo: IAttemptRepository,
        selection_strategy: ISelectionStrategy,
    ) -> None:
        self._task_reader = task_reader
        self._attempt_repo = attempt_repo
        self._strategy = selection_strategy

    def process_attempt_and_select_next(self, dto: SubmitAttemptDTO) -> AttemptResultDTO:
        task = self._task_reader.get_task_by_id(dto.task_id)
        if task is None:
            raise ValueError(f"Задача {dto.task_id} не найдена в банке заданий")

        topic = self._task_reader.get_topic_by_id(task.topic_id)
        if topic is None:
            raise ValueError(f"Тема {task.topic_id} не найдена в графе знаний")

        is_correct = AnswerNormalizer.is_equal(dto.user_answer, task.correct_answer)

        self._attempt_repo.save_attempt(
            user_id=dto.user_id,
            task_id=task.id,
            user_answer=dto.user_answer,
            is_correct=is_correct,
            time_sec=dto.time_spent_sec,
        )

        # Если ученик ошибся — ставим задачу в интервальное повторение (FR-11)
        if not is_correct:
            self._attempt_repo.schedule_spaced_repetition(
                user_id=dto.user_id, task_id=task.id, interval_days=1
            )

        target = self._strategy.compute_target(task, topic, is_correct)
        next_task = self._task_reader.find_adaptive_task(
            topic_id=target.topic_id,
            max_difficulty=target.max_difficulty,
            exclude_task_id=task.id,
        )

        return AttemptResultDTO(
            is_correct=is_correct,
            solution_latex=task.solution_latex,
            selection_reason=target.reason,
            next_task=next_task,
            topic_completed=(next_task is None),
        )
