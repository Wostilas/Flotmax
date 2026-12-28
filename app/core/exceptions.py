class FlotmaxError(Exception):
    """Base exception carrying a stable public error code."""

    code = "FLOTM​​AX_ERROR"


class InvalidProblemError(FlotmaxError):
    code = "INVALID_DATA"


class UnsupportedProblemError(FlotmaxError):
    code = "UNSUPPORTED_PROBLEM"


class UnsupportedSolverError(FlotmaxError):
    code = "UNSUPPORTED_SOLVER"


class SolverUnavailableError(FlotmaxError):
    code = "SOLVER_UNAVAILABLE"


class SolverExecutionError(FlotmaxError):
    code = "SOLVER_FAILURE"


class SolutionValidationError(FlotmaxError):
    code = "VALIDATION_FAILURE"


class ResourceLimitError(FlotmaxError):
    code = "RESOURCE_LIMIT"
