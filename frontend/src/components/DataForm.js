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
  const [nodeColor, setNodeColor] = useState("#1769e0");
  const [nodeSize, setNodeSize] = useState(16);
  const [edgeColor, setEdgeColor] = useState("#20a9bd");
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
      font: { family: fontFamily, color: "#18334f", size: 16, face: fontFamily, bold: true },
      color: { background: nodeColor, border: "#ffffff", highlight: { background: "#20b8c8", border: "#ffffff" } },
      size: nodeSize,
      borderWidth: 3,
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
          font: { align: "middle", color: "#52677f", size: 12, background: "#ffffff" },
          color: { color: isSaturated ? "#e05b61" : edgeColor, highlight: "#1769e0" },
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
      interaction: { hover: true, zoomView: true, dragView: true },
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
        font: { face: fontFamily, color: "#18334f" },
        color: nodeColor,
        size: nodeSize,
      },
      edges: {
        smooth: { type: "dynamic" },
        arrows: { to: { enabled: showArrows, scaleFactor: 0.7 } },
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
  }, [generateGraphData, fontFamily, nodeColor, nodeSize, showArrows]);

  const edgeCount = graphData.reduce(
    (total, row) => total + row.filter((capacity) => capacity > 0).length,
    0
  );

  return (
    <div className="workspace">
      <form onSubmit={handleSubmit} className="panel matrix-panel">
        <div className="panel-heading">
          <div>
            <div className="section-kicker">01 / MODÉLISATION</div>
            <h2>Matrice des capacités</h2>
            <p>Définissez la capacité de chaque arc orienté de votre réseau.</p>
          </div>
          <div className="matrix-count"><strong>{nodes.length}</strong><span>nœuds</span></div>
        </div>

        <div className="node-legend">
          <span><i className="legend-source" /> α · Source</span>
          <span><i className="legend-sink" /> ω · Puits</span>
          <span className="legend-note">Capacité nulle = aucun arc</span>
        </div>

        <div className="matrix-scroll">
          <table className="capacity-table">
            <thead>
              <tr>
                <th scope="col" className="axis-heading">DE / VERS</th>
                {nodes.map((node, index) => (
                  <th scope="col" key={node} className={index === 0 ? "source-heading" : index === nodes.length - 1 ? "sink-heading" : ""}>{node}</th>
                ))}
              </tr>
            </thead>
            <tbody>
              {nodes.map((node, i) => (
                <tr key={node}>
                  <th scope="row" className={i === 0 ? "source-heading" : i === nodes.length - 1 ? "sink-heading" : ""}>{node}</th>
                  {nodes.map((_, j) => (
                    <td key={j} className={i === j ? "diagonal-cell" : ""}>
                      <input
                        aria-label={`Capacité de ${node} vers ${nodes[j]}`}
                        type="number"
                        min="0"
                        step="any"
                        value={graphData[i][j]}
                        onChange={(event) => handleCellChange(i, j, event.target.value)}
                        className="capacity-input"
                        title={`Arc ${node} → ${nodes[j]}`}
                      />
                    </td>
                  ))}
                </tr>
              ))}
            </tbody>
          </table>
        </div>

        <div className="matrix-footer">
          <span>{edgeCount} arc{edgeCount > 1 ? "s" : ""} défini{edgeCount > 1 ? "s" : ""}</span>
          <span>Valeurs positives ou nulles</span>
        </div>

        <div className="form-actions">
          <button type="button" onClick={addNode} disabled={nodes.length >= MAX_NODES} className="button button-secondary">
            <span aria-hidden="true">＋</span> Ajouter un nœud
          </button>
          <button type="submit" disabled={isLoading} className="button button-primary">
            {isLoading ? <><span className="loading-spinner" /> Calcul en cours…</> : <>Calculer le flot maximal <span aria-hidden="true">→</span></>}
          </button>
        </div>
        <p className="form-footnote">La source α et le puits ω sont définis automatiquement.</p>
      </form>

      {errorMessage && <div role="alert" className="alert-error"><strong>Une erreur est survenue</strong><span>{errorMessage}</span></div>}

      {maxFlow !== null ? (
        <section aria-live="polite" className="result-panel">
          <div className="result-icon" aria-hidden="true">↗</div>
          <div className="result-copy"><div className="section-kicker">RÉSULTAT DE L'OPTIMISATION</div><h2>Flot maximal trouvé</h2><p>Valeur totale acheminée de α vers ω</p></div>
          <div className="result-value">{Number(maxFlow.toFixed(4))}<span>unités</span></div>
        </section>
      ) : (
        <div className="result-placeholder">
          <span className="placeholder-icon" aria-hidden="true">∑</span>
          <div><strong>Votre résultat apparaîtra ici</strong><p>Renseignez les capacités de votre graphe puis lancez le calcul.</p></div>
        </div>
      )}

      <section className="panel graph-panel">
        <div className="panel-heading graph-heading">
          <div><div className="section-kicker">02 / VISUALISATION</div><h2>Votre réseau</h2><p>Explorez le graphe et observez les capacités sur chaque arc.</p></div>
          <span className="graph-chip"><i /> Graphe interactif</span>
        </div>
        <div className="graph-canvas" aria-label="Visualisation interactive du graphe" ref={networkRef} />
        <div className="graph-caption"><span>Faites glisser les nœuds pour organiser le réseau.</span><span>Molette : zoom · Glisser : déplacer</span></div>
      </section>

      {steps.length > 0 && (
        <section className="panel steps-panel">
          <div className="panel-heading"><div><div className="section-kicker">03 / DÉCOMPOSITION</div><h2>Étapes du calcul</h2><p>{steps.length} chemin{steps.length > 1 ? "s" : ""} augmentant{steps.length > 1 ? "s" : ""} identifié{steps.length > 1 ? "s" : ""}.</p></div><span className="steps-total">{steps.length} étapes</span></div>
          <ol className="steps-list">
            {steps.map((step, index) => (
              <li key={index} className="step-row">
                <span className="step-number">{String(index + 1).padStart(2, "0")}</span>
                <div className="step-detail"><span className="step-label">Chemin augmentant</span><strong>{step.path.join("  →  ")}</strong></div>
                <div className="step-flow"><span>Flot ajouté</span><strong>+{Number(step.flow.toFixed(4))}</strong></div>
              </li>
            ))}
          </ol>
        </section>
      )}

      <GraphParameters
        nodeColor={nodeColor} setNodeColor={setNodeColor}
        nodeSize={nodeSize} setNodeSize={setNodeSize}
        edgeColor={edgeColor} setEdgeColor={setEdgeColor}
        edgeWidth={edgeWidth} setEdgeWidth={setEdgeWidth}
        showArrows={showArrows} setShowArrows={setShowArrows}
        fontFamily={fontFamily} setFontFamily={setFontFamily}
        isMenuOpen={isMenuOpen} setIsMenuOpen={setIsMenuOpen}
      />
    </div>
  );
}

export default DataForm;
