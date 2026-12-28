"""Flotmax API: calcul du flot maximal par Edmonds-Karp."""

import os
from collections import deque
from math import isfinite
from typing import Any

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, ConfigDict, Field, model_validator


MAX_NODES = 100
MAX_CAPACITY = 1_000_000_000_000
EPSILON = 1e-12


def configured_origins() -> list[str]:
    raw = os.getenv(
        "CORS_ORIGINS",
        "http://localhost:3000,http://127.0.0.1:3000",
    )
    return [origin.strip().rstrip("/") for origin in raw.split(",") if origin.strip()]


app = FastAPI(
    title="Flotmax API",
    description="API de calcul du flot maximal dans un graphe orienté.",
    version="1.0.0",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=configured_origins(),
    allow_credentials=False,
    allow_methods=["GET", "POST", "OPTIONS"],
    allow_headers=["Content-Type"],
)


class DataInput(BaseModel):
    model_config = ConfigDict(extra="forbid")

    graph: list[list[float]]
    nodes: list[str] = Field(min_length=2, max_length=MAX_NODES)
    source: str = Field(min_length=1, max_length=100)
    sink: str = Field(min_length=1, max_length=100)

    @model_validator(mode="after")
    def validate_graph(self):
        size = len(self.nodes)
        if any(not isinstance(node, str) or not node.strip() for node in self.nodes):
            raise ValueError("Chaque nœud doit avoir un nom non vide.")
        if len(set(self.nodes)) != size:
            raise ValueError("Les noms des nœuds doivent être uniques.")
        if len(self.graph) != size:
            raise ValueError("La matrice doit avoir une ligne par nœud.")
        if any(len(row) != size for row in self.graph):
            raise ValueError("La matrice des capacités doit être carrée.")

        for row in self.graph:
            for capacity in row:
                if isinstance(capacity, bool) or not isfinite(capacity):
                    raise ValueError("Les capacités doivent être des nombres finis.")
                if capacity < 0:
                    raise ValueError("Les capacités ne peuvent pas être négatives.")
                if capacity > MAX_CAPACITY:
                    raise ValueError(f"Une capacité dépasse la limite de {MAX_CAPACITY}.")

        if self.source not in self.nodes:
            raise ValueError("Le sommet source n'existe pas dans le graphe.")
        if self.sink not in self.nodes:
            raise ValueError("Le sommet puits n'existe pas dans le graphe.")
        if self.source == self.sink:
            raise ValueError("La source et le puits doivent être différents.")
        return self


def bfs(residual: list[list[float]], source: int, sink: int) -> list[int] | None:
    """Retourne les prédécesseurs d'un chemin augmentant, ou None."""
    parent = [-1] * len(residual)
    visited = [False] * len(residual)
    queue = deque([source])
    visited[source] = True

    while queue:
        current = queue.popleft()
        for neighbor, remaining in enumerate(residual[current]):
            if not visited[neighbor] and remaining > EPSILON:
                parent[neighbor] = current
                if neighbor == sink:
                    return parent
                visited[neighbor] = True
                queue.append(neighbor)
    return None


def ford_fulkerson(
    capacity: list[list[float]], source: int, sink: int
) -> tuple[float, list[dict[str, Any]], list[list[float]], list[list[float]]]:
    """Edmonds-Karp avec suivi du flot net pour gérer les arcs opposés."""
    residual = [row[:] for row in capacity]
    size = len(residual)
    net_flow = [[0.0 for _ in range(size)] for _ in range(size)]
    max_flow = 0.0
    steps: list[dict[str, Any]] = []

    while True:
        parent = bfs(residual, source, sink)
        if parent is None:
            break

        path = []
        current = sink
        path_flow = float("inf")
        while current != source:
            previous = parent[current]
            path_flow = min(path_flow, residual[previous][current])
            path.append(current)
            current = previous
        path.append(source)
        path.reverse()

        if path_flow <= EPSILON or not isfinite(path_flow):
            break

        steps.append({"path": path, "flow": path_flow})
        max_flow += path_flow

        for index in range(1, len(path)):
            previous, current = path[index - 1], path[index]
            residual[previous][current] -= path_flow
            if abs(residual[previous][current]) < EPSILON:
                residual[previous][current] = 0.0
            residual[current][previous] += path_flow
            net_flow[previous][current] += path_flow
            net_flow[current][previous] -= path_flow

    # Deux arcs opposés simultanément ne sont pas nécessaires dans un flot maximal.
    # On annule leur partie commune pour exposer une matrice de flots non négatifs.
    flows = [[0.0 for _ in range(size)] for _ in range(size)]
    for i in range(size):
        for j in range(size):
            if net_flow[i][j] > EPSILON:
                flows[i][j] = net_flow[i][j]

    return max_flow, steps, residual, flows


@app.get("/")
async def root():
    return {"name": "Flotmax API", "status": "ok", "docs": "/docs"}


@app.get("/health")
async def health():
    return {"status": "healthy"}


@app.post("/process_data/")
async def process_data(data: DataInput):
    source = data.nodes.index(data.source)
    sink = data.nodes.index(data.sink)
    max_flow, steps, residual, flows = ford_fulkerson(data.graph, source, sink)

    readable_steps = [
        {
            "path": [data.nodes[index] for index in step["path"]],
            "flow": step["flow"],
        }
        for step in steps
    ]

    return {
        "max_flow": max_flow,
        "steps": readable_steps,
        "residual": residual,
        "flows": flows,
    }


# V2 is mounted separately; the legacy Max Flow routes and algorithm remain unchanged.
from app.api.optimization import router as optimization_v1_router

app.include_router(optimization_v1_router)


# Register the historical implementation through the V2 solver contract.
from app.api.optimization import registry as optimization_registry, router as optimization_v1_router
from app.solvers.max_flow.adapter import LegacyMaxFlowSolver

optimization_registry.register(LegacyMaxFlowSolver(ford_fulkerson))
app.include_router(optimization_v1_router)
