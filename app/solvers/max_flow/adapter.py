from collections.abc import Callable
from math import isfinite
from typing import Any

from app.core.exceptions import InvalidProblemError
from app.core.models import OptimizationProblem, SolverOutput
from app.core.solver_interface import SolverInterface


class LegacyMaxFlowSolver(SolverInterface):
    name = "edmonds_karp"
    version = "legacy-1.0"

    def __init__(self, algorithm: Callable[..., tuple[Any, Any, Any, Any]]) -> None:
        self._algorithm = algorithm

    def supports(self, problem_type: str, problem_version: str) -> bool:
        return problem_type == "max_flow" and problem_version == "1.0"

    def validate(self, problem: OptimizationProblem) -> None:
        data = problem.data
        if set(data) != {"graph", "nodes", "source", "sink"}:
            raise InvalidProblemError("Max Flow data must contain graph, nodes, source and sink only.")
        graph, nodes = data["graph"], data["nodes"]
        if not isinstance(nodes, list) or not 2 <= len(nodes) <= 100:
            raise InvalidProblemError("nodes must contain between 2 and 100 identifiers.")
        if any(not isinstance(node, str) or not node.strip() for node in nodes) or len(set(nodes)) != len(nodes):
            raise InvalidProblemError("Node identifiers must be unique non-empty strings.")
        if not isinstance(graph, list) or len(graph) != len(nodes) or any(not isinstance(row, list) or len(row) != len(nodes) for row in graph):
            raise InvalidProblemError("graph must be a square matrix matching nodes.")
        for row in graph:
            for value in row:
                if isinstance(value, bool) or not isinstance(value, (int, float)) or not isfinite(value) or value < 0 or value > 1_000_000_000_000:
                    raise InvalidProblemError("Capacities must be non-negative numbers no greater than 1e12.")
        if data["source"] not in nodes or data["sink"] not in nodes or data["source"] == data["sink"]:
            raise InvalidProblemError("source and sink must be distinct existing nodes.")
        if problem.constraints or problem.objectives:
            raise InvalidProblemError("Max Flow 1.0 does not accept custom constraints or objectives.")

    def solve(self, problem: OptimizationProblem) -> SolverOutput:
        data = problem.data
        source, sink = data["nodes"].index(data["source"]), data["nodes"].index(data["sink"])
        max_flow, steps, residual, flows = self._algorithm(data["graph"], source, sink)
        readable_steps = [{"path": [data["nodes"][index] for index in step["path"]], "flow": step["flow"]} for step in steps]
        return SolverOutput(
            status="OPTIMAL",
            solution={"max_flow": max_flow, "steps": readable_steps, "residual": residual, "flows": flows},
            objective_score=float(max_flow),
            metrics={"node_count": len(data["nodes"]), "edge_count": sum(1 for row in data["graph"] for value in row if value > 0)},
            diagnostics={"algorithm": "Edmonds-Karp"},
        )
