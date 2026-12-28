# Flotmax V2 — API v1

## Base URL and authentication

The versioned optimization endpoint is:

`POST /api/v1/optimization/solve`

In production, send the service key in the `X-API-Key` header. Configure the secret as `FLOTMAX_API_KEY` in the backend environment. If the application runs with `APP_ENV=production` and the key is missing, the V2 endpoint fails closed with HTTP 503. Local development may run without a key when `APP_ENV` is not `production`.

Interactive OpenAPI documentation is available at `/docs`.

## Assignment 1.0

An item is indivisible: it is assigned to at most one resource. Its complete quantity consumes the resource capacity.

```bash
curl -X POST "$FLO​​TMAX_API_URL/api/v1/optimization/solve" \
  -H "Content-Type: application/json" \
  -H "X-API-Key: $FLOTMAX_API_KEY" \
  -d '{
    "problem_type": "assignment",
    "problem_version": "1.0",
    "solver": {"name": "cp_sat", "time_limit_seconds": 30},
    "data": {
      "items": [
        {"id": "order-101", "quantity": 3},
        {"id": "order-102", "quantity": 2}
      ],
      "resources": [
        {"id": "courier-a", "capacity": 3},
        {"id": "courier-b", "capacity": 2}
      ],
      "eligible_pairs": [
        ["order-101", "courier-a"],
        ["order-102", "courier-b"]
      ]
    },
    "constraints": {},
    "objectives": {
      "primary": {
        "type": "weighted_sum",
        "weights": {"items": 0.5, "packages": 0.5}
      }
    }
  }'
```

Data contract:

- `items`: array of unique `{id, quantity}`; quantity is a positive integer.
- `resources`: array of unique `{id, capacity}`; capacity is a non-negative integer.
- `eligible_pairs`: optional list of allowed `[item_id, resource_id]` pairs. If omitted, every item/resource pair is eligible.
- `constraints`: must be empty in Assignment 1.0; unsupported constraints are rejected, never ignored.
- `objectives.primary`: weighted sum of `items` and `packages`. The default weights are 0.5/0.5.
- Supported solver options: `time_limit_seconds` (greater than 0, at most 120) and `random_seed`.

## Max Flow 1.0

The versioned endpoint can also invoke the existing Edmonds–Karp algorithm:

```json
{
  "problem_type": "max_flow",
  "problem_version": "1.0",
  "data": {
    "graph": [[0, 7], [0, 0]],
    "nodes": ["s", "t"],
    "source": "s",
    "sink": "t"
  }
}
```

The historical `GET /`, `GET /health` and `POST /process_data/` endpoints remain available with their original response contract.

## Result and status

A successful HTTP response contains `request_id`, `status`, problem type/version, solver name/version, `solution`, `objective_score`, `metrics` and `diagnostics`.

- `OPTIMAL`: the solver proved optimality.
- `FEASIBLE`: a valid solution was found, but optimality was not proved.
- `INFEASIBLE`: no solution satisfies the model.
- `UNKNOWN`: the solver could not determine a result within its execution limit.

HTTP 422 indicates invalid or unsupported problem data/options. HTTP 401 indicates an absent or incorrect key. HTTP 503 indicates that production authentication or a required solver is not configured. HTTP 500 indicates an internal solver or validation failure.

Flotmax returns a calculation only. It does not persist or modify customer orders, resources, or any external business database.
