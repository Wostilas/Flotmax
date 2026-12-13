import React, { useCallback, useEffect, useRef, useState } from "react";
import axios from "axios";
import { Network } from "vis-network/peer/esm/vis-network";
import "vis-network/styles/vis-network.css";
import GraphParameters from "./GraphParameters";

const API_URL = (process.env.REACT_APP_API_URL || "http://127.0.0.1:8000").replace(/\/$/, "");
const MAX_NODES = 100;

function nodeLabel(index) {
  let label = "";
  let value = index;
  do {
    label = String.fromCharCode(65 + (value % 26)) + label;
    value = Math.floor(value / 26) - 1;
  } while (value >= 0);
  return label;
}

function DataForm() {
  const [nodes, setNodes] = useState(["α", "ω"]);
  const [graphData, setGraphData] = useState([[0, 0], [0, 0]]);
  const [maxFlow, setMaxFlow] = useState(null);
  const [steps, setSteps] = useState([]);
  const [residualGraph, setResidualGraph] = useState(null);
  const [flows, setFlows] = useState(null);
  const [isLoading, setIsLoading] = useState(false);
  const [errorMessage, setErrorMessage] = useState("");

  const [isMenuOpen, setIsMenuOpen] = useState(false);
  const [nodeColor, setNodeColor] = useState("#062a7d");
  const [nodeSize, setNodeSize] = useState(10);
  const [edgeColor, setEdgeColor] = useState("#007bff");
  const [edgeWidth, setEdgeWidth] = useState(2);
  const [showArrows, setShowArrows] = useState(true);
  const [fontFamily, setFontFamily] = useState("Arial");

  const networkRef = useRef(null);
  const networkInstanceRef = useRef(null);

  const clearResult = () => {
    setMaxFlow(null);
    setSteps([]);
    setResidualGraph(null);
    setFlows(null);
  };

  const handleCellChange = (i, j, value) => {
    const parsed = value === "" ? 0 : Number(value);
    if (!Number.isFinite(parsed) || parsed < 0) return;
    setGraphData((current) =>
      current.map((row, rowIndex) =>
        rowIndex === i
          ? row.map((cell, columnIndex) => (columnIndex === j ? parsed : cell))
          : row
      )
    );
    clearResult();
    setErrorMessage("");
  };

  const addNode = () => {
    if (nodes.length >= MAX_NODES) {
      setErrorMessage(`La limite de ${MAX_NODES} nœuds est atteinte.`);
      return;
    }

    const internalCount = nodes.length - 2;
    const newNodes = ["α", ...nodes.slice(1, -1), nodeLabel(internalCount), "ω"];
    const newSize = newNodes.length;
    const newGraphData = Array.from({ length: newSize }, (_, row) =>
      Array.from({ length: newSize }, (_, column) =>
        row < graphData.length && column < graphData.length
          ? graphData[row][column]
          : 0
      )
    );

    setNodes(newNodes);
    setGraphData(newGraphData);
    clearResult();
    setErrorMessage("");
  };

  const handleSubmit = async (event) => {
    event.preventDefault();
    setIsLoading(true);
    setErrorMessage("");

    try {
      const response = await axios.post(`${API_URL}/process_data/`, {
        graph: graphData,
        nodes,
        source: nodes[0],
        sink: nodes[nodes.length - 1],
      });

      setMaxFlow(response.data.max_flow);
      setSteps(response.data.steps || []);
      setResidualGraph(response.data.residual || null);
      setFlows(response.data.flows || null);
    } catch (error) {
      const detail = error.response?.data?.detail;
      const message = Array.isArray(detail)
        ? detail.map((item) => item.msg).join(" ; ")
        : typeof detail === "string"
          ? detail
          : error.response?.data?.error || error.message;
      setErrorMessage(`Le calcul a échoué : ${message || "erreur inconnue"}`);
      clearResult();
    } finally {
      setIsLoading(false);
    }
  };

  const generateGraphData = useCallback(() => {
    const visNodes = nodes.map((node, index) => ({
      id: node,
      label: node,
      font: { family: fontFamily },
      color: nodeColor,
      size: nodeSize,
      ...(index === 0
        ? { fixed: { x: true, y: true }, x: -600, y: 0 }
        : index === nodes.length - 1
          ? { fixed: { x: true, y: true }, x: 300, y: 0 }
          : {}),
    }));

    const visEdges = [];
    for (let i = 0; i < graphData.length; i += 1) {
      for (let j = 0; j < graphData[i].length; j += 1) {
        const capacity = graphData[i][j];
        if (capacity <= 0) continue;
        const flow = flows?.[i]?.[j] ?? 0;
        const isSaturated = residualGraph?.[i]?.[j] <= 1e-12;
        visEdges.push({
          from: nodes[i],
          to: nodes[j],
          label: `${Number(flow.toFixed(4))}/${capacity}`,
          font: { align: "middle" },
          color: isSaturated ? "red" : edgeColor,
          width: edgeWidth,
          arrows: showArrows ? "to" : undefined,
        });
      }
    }
    return { nodes: visNodes, edges: visEdges };
  }, [nodes, fontFamily, nodeColor, nodeSize, graphData, flows, residualGraph, edgeColor, edgeWidth, showArrows]);

  useEffect(() => {
    if (!networkRef.current) return undefined;

    if (networkInstanceRef.current) {
      networkInstanceRef.current.destroy();
      networkInstanceRef.current = null;
    }

    const options = {
      layout: { improvedLayout: true },
      physics: {
        enabled: true,
        solver: "forceAtlas2Based",
        forceAtlas2Based: {
          gravitationalConstant: -50,
          centralGravity: 0.01,
          springLength: 150,
          springConstant: 0.08,
        },
        stabilization: { iterations: 200 },
      },
      nodes: {
        shape: "dot",
        font: { face: fontFamily },
        color: nodeColor,
        size: nodeSize,
      },
      edges: {
        smooth: true,
        arrows: { to: { enabled: showArrows } },
      },
    };

    networkInstanceRef.current = new Network(
      networkRef.current,
      generateGraphData(),
      options
    );

    return () => {
      if (networkInstanceRef.current) {
        networkInstanceRef.current.destroy();
        networkInstanceRef.current = null;
      }
    };
  }, [
    generateGraphData,
    fontFamily,
    nodeColor,
    nodeSize,
    showArrows,
  ]);

  return (
    <div style={styles.container}>
      <form onSubmit={handleSubmit} style={styles.form}>
        <h3 style={styles.title}>Graphe - Saisie des arcs</h3>
        <p style={styles.hint}>
          Saisissez les capacités dans la matrice. La première ligne représente la source α
          et la dernière le puits ω.
        </p>
        <div style={styles.tableWrapper}>
          <table style={styles.table}>
            <thead>
              <tr>
                <th scope="col">De / Vers</th>
                {nodes.map((node) => <th scope="col" key={node}>{node}</th>)}
              </tr>
            </thead>
            <tbody>
              {nodes.map((node, i) => (
                <tr key={node}>
                  <th scope="row">{node}</th>
                  {nodes.map((_, j) => (
                    <td key={j}>
                      <input
                        aria-label={`Capacité de ${node} vers ${nodes[j]}`}
                        type="number"
                        min="0"
                        step="any"
                        value={graphData[i][j]}
                        onChange={(event) => handleCellChange(i, j, event.target.value)}
                        style={styles.input}
                      />
                    </td>
                  ))}
                </tr>
              ))}
            </tbody>
          </table>
        </div>

        <div style={styles.actions}>
          <button type="button" onClick={addNode} style={styles.button}>
            ➕ Ajouter un nœud
          </button>
          <button type="submit" disabled={isLoading} style={styles.button}>
            {isLoading ? "Calcul en cours…" : "🔁 Lancer le calcul"}
          </button>
        </div>
      </form>

      {errorMessage && <p role="alert" style={styles.error}>{errorMessage}</p>}

      {maxFlow !== null && (
        <section aria-live="polite" style={styles.result}>
          <h2>Flot maximal</h2>
          <p>{Number(maxFlow.toFixed(4))}</p>
        </section>
      )}

      {steps.length > 0 && (
        <section style={styles.stepsContainer}>
          <h3>Étapes du calcul</h3>
          <ol>
            {steps.map((step, index) => (
              <li key={index} style={styles.stepItem}>
                <strong>Chemin :</strong> {step.path.join(" → ")}{" "}
                | <strong>Flot augmenté :</strong> {Number(step.flow.toFixed(4))}
              </li>
            ))}
          </ol>
        </section>
      )}

      <div
        aria-label="Visualisation du graphe"
        style={styles.graphContainer}
        ref={networkRef}
      />

      <GraphParameters
        nodeColor={nodeColor}
        setNodeColor={setNodeColor}
        nodeSize={nodeSize}
        setNodeSize={setNodeSize}
        edgeColor={edgeColor}
        setEdgeColor={setEdgeColor}
        edgeWidth={edgeWidth}
        setEdgeWidth={setEdgeWidth}
        showArrows={showArrows}
        setShowArrows={setShowArrows}
        fontFamily={fontFamily}
        setFontFamily={setFontFamily}
        isMenuOpen={isMenuOpen}
        setIsMenuOpen={setIsMenuOpen}
      />
    </div>
  );
}

const styles = {
  container: {
    fontFamily: "Segoe UI, sans-serif",
    padding: "30px 20px",
    maxWidth: "1100px",
    width: "calc(100% - 40px)",
    boxSizing: "border-box",
    margin: "24px auto",
    backgroundColor: "#e5e5e5",
    borderRadius: "12px",
    boxShadow: "0 0 15px rgba(0,0,0,0.1)",
  },
  form: { display: "flex", flexDirection: "column", gap: "16px" },
  hint: { margin: 0, color: "#444", lineHeight: 1.5 },
  tableWrapper: { width: "100%", overflowX: "auto" },
  table: {
    width: "100%",
    borderCollapse: "collapse",
    backgroundColor: "#fff",
    border: "1px solid #ddd",
  },
  input: {
    padding: "8px",
    borderRadius: "6px",
    border: "1px solid #5dade2",
    fontSize: "14px",
    width: "76px",
    boxSizing: "border-box",
  },
  actions: { display: "flex", gap: "10px", marginTop: "10px", flexWrap: "wrap" },
  button: {
    padding: "12px 24px",
    backgroundColor: "#4a00e0",
    color: "#fff",
    border: "none",
    borderRadius: "8px",
    cursor: "pointer",
    fontWeight: "bold",
    fontSize: "16px",
  },
  result: {
    marginTop: "24px",
    fontSize: "20px",
    backgroundColor: "#e6ffe6",
    padding: "15px 25px",
    borderRadius: "8px",
    border: "1px solid #b2ffb2",
  },
  error: {
    marginTop: "18px",
    padding: "12px 16px",
    backgroundColor: "#ffe8e8",
    color: "#8b1e1e",
    border: "1px solid #e6aaaa",
    borderRadius: "8px",
  },
  stepsContainer: {
    marginTop: "20px",
    backgroundColor: "#fff8dc",
    padding: "15px 20px",
    borderRadius: "8px",
    border: "1px solid #ffe58f",
  },
  stepItem: { marginBottom: "8px" },
  graphContainer: {
    width: "100%",
    height: "600px",
    marginTop: "32px",
    backgroundColor: "#fff",
    border: "1px solid #ddd",
    borderRadius: "8px",
  },
  title: {
    fontSize: "clamp(22px, 4vw, 30px)",
    fontWeight: "bold",
    textAlign: "center",
    color: "#4a00e0",
    margin: "0 0 8px",
  },
};

export default DataForm;
