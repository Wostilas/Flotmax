from dataclasses import dataclass, field
from typing import Any


@dataclass(frozen=True)
class OptimizationProblem:
    problem_type: str
    problem_version: str
    data: dict[str, Any]
    constraints: dict[str, Any] = field(default_factory=dict)
    objectives: dict[str, Any] = field(default_factory=dict)
    options: dict[str, Any] = field(default_factory=dict)


@dataclass(frozen=True)
class SolverOptions:
    time_limit_seconds: float = 30.0
    random_seed: int = 1


@dataclass
class SolverOutput:
    status: str
    solution: dict[str, Any]
    objective_score: float | None = None
    metrics: dict[str, Any] = field(default_factory=dict)
    diagnostics: dict[str, Any] = field(default_factory=dict)


@dataclass
class OptimizationResult:
    request_id: str
    status: str
    problem_type: str
    problem_version: str
    solver: dict[str, str]
    solution: dict[str, Any]
    objective_score: float | None
    metrics: dict[str, Any]
    diagnostics: dict[str, Any]

    def to_dict(self) -> dict[str, Any]:
        return {
            "request_id": self.request_id,
            "status": self.status,
            "problem_type": self.problem_type,
            "problem_version": self.problem_version,
            "solver": self.solver,
            "solution": self.solution,
            "objective_score": self.objective_score,
            "metrics": self.metrics,
            "diagnostics": self.diagnostics,
        }
