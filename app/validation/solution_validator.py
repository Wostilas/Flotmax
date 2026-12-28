from app.core.models import OptimizationProblem
from app.core.exceptions import InvalidProblemError


def validate_solution(problem: OptimizationProblem, solution: dict) -> bool:
    if problem.problem_type == "assignment":
        return _validate_assignment(problem, solution)
    if problem.problem_type == "max_flow":
        return _validate_max_flow(problem, solution)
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


def _validate_max_flow(problem: OptimizationProblem, solution: dict) -> bool:
    import math

    data = problem.data
    graph = data["graph"]
    nodes = data["nodes"]
    flows = solution.get("flows")
    value = solution.get("max_flow")
    if not isinstance(flows, list) or len(flows) != len(nodes) or not isinstance(value, (int, float)) or not math.isfinite(value) or value < 0:
        return False
    if any(not isinstance(row, list) or len(row) != len(nodes) for row in flows):
        return False
    for i, row in enumerate(flows):
        for j, flow in enumerate(row):
            if isinstance(flow, bool) or not isinstance(flow, (int, float)) or not math.isfinite(flow) or flow < -1e-8 or flow > graph[i][j] + 1e-8:
                return False
    residual = solution.get("residual")
    if not isinstance(residual, list) or len(residual) != len(nodes) or any(not isinstance(row, list) or len(row) != len(nodes) for row in residual):
        return False
    if any(isinstance(value, bool) or not isinstance(value, (int, float)) or not math.isfinite(value) or value < -1e-8 for row in residual for value in row):
        return False
    source, sink = nodes.index(data["source"]), nodes.index(data["sink"])
    reachable = {source}
    queue = [source]
    while queue:
        current = queue.pop(0)
        for neighbor, remaining in enumerate(residual[current]):
            if remaining > 1e-12 and neighbor not in reachable:
                reachable.add(neighbor)
                queue.append(neighbor)
    if sink in reachable:
        return False
    for node in range(len(nodes)):
        net_out = sum(flows[node]) - sum(flows[index][node] for index in range(len(nodes)))
        expected = value if node == source else (-value if node == sink else 0.0)
        if abs(net_out - expected) > 1e-7:
            return False
    return True
