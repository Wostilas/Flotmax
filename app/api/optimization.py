from fastapi import APIRouter, HTTPException
from pydantic import BaseModel, ConfigDict, Field

from app.core.exceptions import FlotmaxError
from app.core.models import OptimizationProblem
from app.core.optimization_engine import OptimizationEngine
from app.core.problem_registry import ProblemRegistry
from app.solvers.assignment.cp_sat_solver import CpSatAssignmentSolver


router = APIRouter(prefix="/api/v1/optimization", tags=["optimization-v1"])
registry = ProblemRegistry()
registry.register(CpSatAssignmentSolver())
engine = OptimizationEngine(registry)


class SolverRequest(BaseModel):
    model_config = ConfigDict(extra="forbid")
    name: str | None = None
    time_limit_seconds: float = Field(default=30, gt=0, le=120)
    random_seed: int = Field(default=1, ge=0, le=2_147_483_647)


class OptimizationRequest(BaseModel):
    model_config = ConfigDict(extra="forbid")
    problem_type: str = Field(min_length=1, max_length=80)
    problem_version: str = Field(min_length=1, max_length=20)
    solver: SolverRequest = Field(default_factory=SolverRequest)
    data: dict
    constraints: dict = Field(default_factory=dict)
    objectives: dict = Field(default_factory=dict)
    options: dict = Field(default_factory=dict)


@router.post("/solve")
def solve(request: OptimizationRequest):
    options = {**request.options, "time_limit_seconds": request.solver.time_limit_seconds, "random_seed": request.solver.random_seed}
    problem = OptimizationProblem(
        problem_type=request.problem_type, problem_version=request.problem_version,
        data=request.data, constraints=request.constraints,
        objectives=request.objectives, options=options,
    )
    try:
        result = engine.solve(problem, request.solver.name)
        return result.to_dict()
    except FlotmaxError as exc:
        status_code = {
            "INVALID_DATA": 422, "UNSUPPORTED_PROBLEM": 422,
            "UNSUPPORTED_SOLVER": 422, "SOLVER_UNAVAILABLE": 503,
            "SOLVER_FAILURE": 500, "VALIDATION_FAILURE": 500,
            "RESOURCE_LIMIT": 429,
        }.get(exc.code, 400)
        raise HTTPException(status_code=status_code, detail={"code": exc.code, "message": str(exc)}) from exc
