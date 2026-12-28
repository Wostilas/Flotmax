from time import perf_counter
from uuid import uuid4

from app.core.exceptions import SolutionValidationError
from app.core.models import OptimizationProblem, OptimizationResult
from app.core.problem_registry import ProblemRegistry
from app.validation.solution_validator import validate_solution


class OptimizationEngine:
    def __init__(self, registry: ProblemRegistry) -> None:
        self.registry = registry

    def solve(self, problem: OptimizationProblem, solver_name: str | None = None) -> OptimizationResult:
        started = perf_counter()
        solver = self.registry.resolve(problem.problem_type, problem.problem_version, solver_name)
        solver.validate(problem)
        output = solver.solve(problem)
        if output.status in {"OPTIMAL", "FEASIBLE"}:
            if not validate_solution(problem, output.solution):
                raise SolutionValidationError("The solver returned a solution that violates the problem constraints.")
        elapsed_ms = round((perf_counter() - started) * 1000, 3)
        diagnostics = {**output.diagnostics, "execution_time_ms": elapsed_ms}
        return OptimizationResult(
            request_id=str(uuid4()), status=output.status,
            problem_type=problem.problem_type, problem_version=problem.problem_version,
            solver=solver.descriptor(), solution=output.solution,
            objective_score=output.objective_score, metrics=output.metrics,
            diagnostics=diagnostics,
        )
