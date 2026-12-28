from app.core.exceptions import UnsupportedProblemError, UnsupportedSolverError
from app.core.solver_interface import SolverInterface


class ProblemRegistry:
    def __init__(self) -> None:
        self._solvers: list[SolverInterface] = []

    def register(self, solver: SolverInterface) -> None:
        if any(item.name == solver.name for item in self._solvers):
            raise ValueError(f"Solver already registered: {solver.name}")
        self._solvers.append(solver)

    def resolve(self, problem_type: str, problem_version: str, requested_solver: str | None = None) -> SolverInterface:
        candidates = [s for s in self._solvers if s.supports(problem_type, problem_version)]
        if requested_solver:
            selected = next((s for s in candidates if s.name == requested_solver), None)
            if selected is None:
                if any(s.name == requested_solver for s in self._solvers):
                    raise UnsupportedSolverError(f"Solver '{requested_solver}' does not support {problem_type} {problem_version}.")
                raise UnsupportedSolverError(f"Unknown solver: {requested_solver}")
            return selected
        if not candidates:
            raise UnsupportedProblemError(f"No solver supports {problem_type} {problem_version}.")
        return candidates[0]
