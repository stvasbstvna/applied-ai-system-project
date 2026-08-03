"""Goal use cases and explicit human-controlled persistence."""

from src.logger import logger
from src.models import Goal, GoalCreate
from src.storage import TaskStorage


class GoalService:
    def __init__(self, storage: TaskStorage) -> None:
        self.storage = storage

    def create_goal(self, data: GoalCreate) -> Goal:
        goal = self.storage.create_goal(Goal(**data.model_dump()))
        logger.info("goal_created goal_id=%s", goal.id)
        return goal

    def list_goals(self, *, include_completed: bool = True) -> list[Goal]:
        return self.storage.list_goals(include_completed=include_completed)

    def complete_goal(self, goal_id: str) -> Goal:
        goal = self.storage.set_goal_completed(goal_id, True)
        logger.info("goal_completed goal_id=%s", goal_id)
        return goal

    def delete_goal(self, goal_id: str) -> None:
        if not self.storage.delete_goal(goal_id):
            raise KeyError(f"Goal not found: {goal_id}")
        logger.info("goal_deleted goal_id=%s", goal_id)
