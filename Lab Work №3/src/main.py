from models import SubmitAttemptDTO
from domain import KnowledgeGraphEngine, SafeMlSelectionStrategy
from repositories import InMemoryTaskRepository, InMemoryAttemptRepository
from service import AdaptiveSelectionService


def run_demo() -> None:
    # Инициализация зависимостей (Dependency Injection)
    task_repo = InMemoryTaskRepository()
    attempt_repo = InMemoryAttemptRepository()
    graph_engine = KnowledgeGraphEngine()
    strategy = SafeMlSelectionStrategy(fallback_engine=graph_engine, ml_available=False)

    service = AdaptiveSelectionService(
        task_reader=task_repo,
        attempt_repo=attempt_repo,
        selection_strategy=strategy,
    )

    print("=== СЦЕНАРИЙ 1: Ученик решает задачу верно ===")
    res1 = service.process_attempt_and_select_next(
        SubmitAttemptDTO(user_id="student-42", task_id="t-201", user_answer="3", time_spent_sec=45)
    )
    print(f"Ответ верный: {res1.is_correct}")
    print(f"Решение: {res1.solution_latex}")
    print(f"Решение алгоритма: {res1.selection_reason}")
    print(f"Следующая задача: {res1.next_task.statement_latex if res1.next_task else 'Нет'}\n")

    print("=== СЦЕНАРИЙ 2: Ученик ошибается (спуск по графу знаний + интервальное повторение) ===")
    res2 = service.process_attempt_and_select_next(
        SubmitAttemptDTO(user_id="student-42", task_id="t-201", user_answer="5", time_spent_sec=90)
    )
    print(f"Ответ верный: {res2.is_correct}")
    print(f"Решение: {res2.solution_latex}")
    print(f"Решение алгоритма: {res2.selection_reason}")
    print(f"Следующая задача: {res2.next_task.statement_latex if res2.next_task else 'Нет'}")
    print(f"Очередь повторений ученика: {attempt_repo.review_queue}")


if __name__ == "__main__":
    run_demo()
