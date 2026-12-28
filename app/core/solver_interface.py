from abc import ABC, abstractmethod
from typing import Any

from app.core.models import OptimizationProblem, SolverOutput


class SolverInterface(ABC):
    name: str
    version: str

    @abstractmethod
    def supports(self, problem_type: str, problem_version: str) -> bool:
        raise NotImplementedError

    @abstractmethod
    def validate(self, problem: OptimizationProblem) -> None:
        raise NotImplementedError

    @abstractmethod
    def solve(self, problem: OptimizationProblem) -> SolverOutput:
        raise NotImplementedError

    def descriptor(self) -> dict[str, str]:
        return {"name": self.name, "version": self.version}
