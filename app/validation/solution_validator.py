from app.core.models import OptimizationProblem
from app.core.exceptions import InvalidProblemError


def validate_solution(problem: OptimizationProblem, solution: dict) -> bool:
    if problem.problem_type == "assignment":
        return _validate_assignment(problem, solution)
    raise InvalidProblemError(f"No independent validator for {problem.problem_type}.")


def _validate_assignment(problem: OptimizationProblem, solution: dict) -> bool:
    items = {item["id"]: item["quantity"] for item in problem.data["items"]}
    capacities = {resource["id"]: resource["capacity"] for resource in problem.data["resources"]}
    eligible = problem.data.get("eligible_pairs")
    allowed = set(map(tuple, eligible)) if eligible is not None else None
    assigned: dict[str, str] = {}
    loads = {resource_id: 0 for resource_id in capacities}
    assignments = solution.get("assignments")
    if not isinstance(assignments, list):
        return False
    for entry in assignments:
        if not isinstance(entry, dict):
            return False
        item_id, resource_id = entry.get("item_id"), entry.get("resource_id")
        if item_id not in items or resource_id not in capacities or item_id in assigned:
            return False
        if allowed is not None and (item_id, resource_id) not in allowed:
            return False
        assigned[item_id] = resource_id
        loads[resource_id] += items[item_id]
    if any(loads[key] > capacities[key] for key in capacities):
        return False
    expected_unassigned = sorted(set(items) - set(assigned))
    actual_unassigned = solution.get("unassigned_items")
    return sorted(actual_unassigned or []) == expected_unassigned
