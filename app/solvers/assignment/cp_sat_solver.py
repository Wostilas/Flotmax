from math import isfinite
from time import perf_counter
from typing import Any

from app.core.exceptions import InvalidProblemError, SolverUnavailableError
from app.core.models import OptimizationProblem, SolverOutput
from app.core.solver_interface import SolverInterface


class CpSatAssignmentSolver(SolverInterface):
    name = "cp_sat"
    version = "1.0"

    def supports(self, problem_type: str, problem_version: str) -> bool:
        return problem_type == "assignment" and problem_version == "1.0"

    def validate(self, problem: OptimizationProblem) -> None:
        data = problem.data
        if set(data) - {"items", "resources", "eligible_pairs"}:
            raise InvalidProblemError("Unsupported assignment data fields.")
        items, resources = data.get("items"), data.get("resources")
        if not isinstance(items, list) or not isinstance(resources, list):
            raise InvalidProblemError("'items' and 'resources' must be arrays.")
        if len(items) > 500 or len(resources) > 100:
            raise InvalidProblemError("Assignment size exceeds the configured limit (500 items, 100 resources).")
        item_ids, resource_ids = set(), set()
        for item in items:
            if not isinstance(item, dict) or set(item) != {"id", "quantity"}:
                raise InvalidProblemError("Each item must contain exactly 'id' and 'quantity'.")
            identifier, quantity = item["id"], item["quantity"]
            if not isinstance(identifier, str) or not identifier.strip() or identifier in item_ids:
                raise InvalidProblemError("Item identifiers must be unique non-empty strings.")
            if isinstance(quantity, bool) or not isinstance(quantity, int) or quantity <= 0 or quantity > 1_000_000_000_000:
                raise InvalidProblemError("Item quantity must be a positive integer.")
            item_ids.add(identifier)
        for resource in resources:
            if not isinstance(resource, dict) or set(resource) != {"id", "capacity"}:
                raise InvalidProblemError("Each resource must contain exactly 'id' and 'capacity'.")
            identifier, capacity = resource["id"], resource["capacity"]
            if not isinstance(identifier, str) or not identifier.strip() or identifier in resource_ids:
                raise InvalidProblemError("Resource identifiers must be unique non-empty strings.")
            if isinstance(capacity, bool) or not isinstance(capacity, int) or capacity < 0 or capacity > 1_000_000_000_000:
                raise InvalidProblemError("Resource capacity must be a non-negative integer.")
            resource_ids.add(identifier)
        pairs = data.get("eligible_pairs")
        if pairs is not None:
            if not isinstance(pairs, list):
                raise InvalidProblemError("eligible_pairs must be an array.")
            for pair in pairs:
                if not isinstance(pair, list) or len(pair) != 2 or pair[0] not in item_ids or pair[1] not in resource_ids:
                    raise InvalidProblemError("Each eligible pair must reference an existing item and resource.")
        if problem.constraints:
            raise InvalidProblemError("No additional hard constraints are supported by assignment 1.0 yet.")
        objectives = problem.objectives or {"primary": {"type": "weighted_sum", "weights": {"items": 0.5, "packages": 0.5}}}
        if set(objectives) - {"primary"}:
            raise InvalidProblemError("Unsupported objective configuration.")
        primary = objectives.get("primary", {})
        if primary.get("type") != "weighted_sum" or set(primary.get("weights", {})) - {"items", "packages"}:
            raise InvalidProblemError("Supported objective: weighted_sum with items/packages weights.")
        weights = primary.get("weights", {})
        if not weights or any(isinstance(v, bool) or not isinstance(v, (int, float)) or not isfinite(v) or v < 0 for v in weights.values()):
            raise InvalidProblemError("Objective weights must be finite non-negative numbers.")
        weight_total = sum(weights.values())
        if not isfinite(weight_total) or weight_total <= 0:
            raise InvalidProblemError("The sum of objective weights must be finite and positive.")
        if problem.options and set(problem.options) - {"time_limit_seconds", "random_seed"}:
            raise InvalidProblemError("Unsupported solver options.")
        limit = problem.options.get("time_limit_seconds", 30)
        if isinstance(limit, bool) or not isinstance(limit, (int, float)) or not 0 < limit <= 120:
            raise InvalidProblemError("time_limit_seconds must be greater than 0 and at most 120.")

    def solve(self, problem: OptimizationProblem) -> SolverOutput:
        try:
            from ortools.sat.python import cp_model
        except ImportError as exc:
            raise SolverUnavailableError("OR-Tools is not installed.") from exc

        started = perf_counter()
        items = problem.data["items"]
        resources = problem.data["resources"]
        item_ids = [item["id"] for item in items]
        resource_ids = [resource["id"] for resource in resources]
        quantities = {item["id"]: item["quantity"] for item in items}
        capacities = {resource["id"]: resource["capacity"] for resource in resources}
        eligible_pairs = problem.data.get("eligible_pairs")
        eligible = set(map(tuple, eligible_pairs)) if eligible_pairs is not None else {(i, r) for i in item_ids for r in resource_ids}

        model = cp_model.CpModel()
        variables = {(i, r): model.NewBoolVar(f"assign_{n}_{m}")
                     for n, i in enumerate(item_ids) for m, r in enumerate(resource_ids) if (i, r) in eligible}
        for item_id in item_ids:
            candidates = [variables[(item_id, rid)] for rid in resource_ids if (item_id, rid) in variables]
            if candidates:
                model.Add(sum(candidates) <= 1)
        for resource_id in resource_ids:
            load = sum(quantities[item_id] * variables[(item_id, resource_id)]
                       for item_id in item_ids if (item_id, resource_id) in variables)
            model.Add(load <= capacities[resource_id])

        weights = (problem.objectives or {"primary": {"type": "weighted_sum", "weights": {"items": 0.5, "packages": 0.5}}}).get("primary", {}).get("weights", {"items": 0.5, "packages": 0.5})
        weight_total = sum(weights.values())
        item_weight = int(round(weights.get("items", 0) / weight_total * 1_000_000))
        package_weight = int(round(weights.get("packages", 0) / weight_total * 1_000_000))
        total_packages = sum(quantities.values())
        objective_terms = []
        for (item_id, _), variable in variables.items():
            if items:
                objective_terms.append(item_weight * variable)
            if total_packages:
                objective_terms.append(package_weight * quantities[item_id] * variable)
        # Normalize both criteria so the weights represent relative importance.
        normalized_terms = []
        for (item_id, _), variable in variables.items():
            if items and item_weight:
                normalized_terms.append(int(round(item_weight * 1_000_000 / len(items))) * variable)
            if total_packages and package_weight:
                normalized_terms.append(int(round(package_weight * 1_000_000 / total_packages)) * quantities[item_id] * variable)
        model.Maximize(sum(normalized_terms) if normalized_terms else 0)

        solver = cp_model.CpSolver()
        solver.parameters.max_time_in_seconds = float(problem.options.get("time_limit_seconds", 30))
        solver.parameters.random_seed = int(problem.options.get("random_seed", 1))
        status_code = solver.Solve(model)
        status_map = {cp_model.OPTIMAL: "OPTIMAL", cp_model.FEASIBLE: "FEASIBLE", cp_model.INFEASIBLE: "INFEASIBLE", cp_model.UNKNOWN: "UNKNOWN"}
        status = status_map.get(status_code, "UNKNOWN")
        if status not in {"OPTIMAL", "FEASIBLE"}:
            return SolverOutput(status=status, solution={}, diagnostics={"solver_status": solver.StatusName(status_code), "wall_time_seconds": solver.WallTime()})

        assignments = [{"item_id": item_id, "resource_id": resource_id}
                       for (item_id, resource_id), variable in variables.items() if solver.Value(variable)]
        assigned_ids = {entry["item_id"] for entry in assignments}
        loads = {rid: sum(quantities[e["item_id"]] for e in assignments if e["resource_id"] == rid) for rid in resource_ids}
        assigned_packages = sum(quantities[item_id] for item_id in assigned_ids)
        count_ratio = len(assigned_ids) / len(items) if items else 0.0
        package_ratio = assigned_packages / total_packages if total_packages else 0.0
        active_weights = (weights.get("items", 0) if items else 0) + (weights.get("packages", 0) if total_packages else 0)
        score = ((weights.get("items", 0) * count_ratio if items else 0) + (weights.get("packages", 0) * package_ratio if total_packages else 0)) / active_weights if active_weights else 0.0
        return SolverOutput(
            status=status,
            solution={"assignments": assignments, "unassigned_items": sorted(set(item_ids) - assigned_ids)},
            objective_score=round(score, 8),
            metrics={"total_items": len(items), "assigned_items": len(assigned_ids), "total_packages": total_packages, "assigned_packages": assigned_packages, "resource_loads": loads},
            diagnostics={"solver_status": solver.StatusName(status_code), "wall_time_seconds": solver.WallTime(), "variables": len(variables), "constraints": len(model.Proto().constraints)},
        )
