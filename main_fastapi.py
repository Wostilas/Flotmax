from fastapi import FastAPI
from pydantic import BaseModel
from fastapi.middleware.cors import CORSMiddleware
import numpy as np

app = FastAPI()

origins = [
    "http://localhost:3000",
    "http://127.0.0.1:3000",
]

app.add_middleware(
    CORSMiddleware,
    allow_origins=origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

class DataInput(BaseModel):
    graph: list
    nodes: list
    source: str
    sink: str

def bfs(capacity, source, sink, parent):
    visited = [False] * len(capacity)
    queue = [source]
    visited[source] = True

    while queue:
        u = queue.pop(0)
        for v, capacity_uv in enumerate(capacity[u]):
            if not visited[v] and capacity_uv > 0:
                queue.append(v)
                visited[v] = True
                parent[v] = u
                if v == sink:
                    return True
    return False

def ford_fulkerson(capacity, source, sink):
    parent = [-1] * len(capacity)
    max_flow = 0
    steps = []
    original = np.array(capacity).copy()

    while bfs(capacity, source, sink, parent):
        path_flow = float('inf')
        s = sink
        path = []

        while s != source:
            path.insert(0, s)
            path_flow = min(path_flow, capacity[parent[s]][s])
            s = parent[s]
        path.insert(0, source)

        steps.append({"path": path.copy(), "flow": path_flow})

        max_flow += path_flow
        v = sink
        while v != source:
            u = parent[v]
            capacity[u][v] -= path_flow
            capacity[v][u] += path_flow
            v = parent[v]

    # Calcul des flots effectifs
    flow_matrix = original - np.array(capacity)
    return max_flow, steps, capacity, flow_matrix.tolist()

@app.post("/process_data/")
async def process_data(data: DataInput):
    nodes = data.nodes
    graph = np.array(data.graph)
    source_name = data.source
    sink_name = data.sink

    try:
        source = nodes.index(source_name)
        sink = nodes.index(sink_name)
    except ValueError:
        return {"error": "Source ou sink invalide."}

    max_flow, steps, residual, flows = ford_fulkerson(graph.tolist(), source, sink)

    readable_steps = [{
        "path": [nodes[i] for i in step["path"]],
        "flow": step["flow"]
    } for step in steps]

    return {
        "max_flow": max_flow,
        "steps": readable_steps,
        "residual": residual,
        "flows": flows
    }
