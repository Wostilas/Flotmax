import React, { useState, useEffect, useRef } from "react";
import axios from "axios";
import { Network } from "vis-network/peer/esm/vis-network";
import "vis-network/styles/vis-network.css";
import GraphParameters from "./GraphParameters";

function DataForm() {
  const [nodes, setNodes] = useState(["α", "ω"]);
  const [graphData, setGraphData] = useState(
    Array(2)
      .fill()
      .map(() => Array(2).fill(0))
  );
  const [maxFlow, setMaxFlow] = useState(null);
  const [steps, setSteps] = useState([]);
  const [residualGraph, setResidualGraph] = useState(null);
  const [flows, setFlows] = useState(null); // 

  // Paramètres personnalisables
  const [isMenuOpen, setIsMenuOpen] = useState(false);
  const [nodeColor, setNodeColor] = useState("#062a7d");
  const [nodeSize, setNodeSize] = useState(10);
  const [edgeColor, setEdgeColor] = useState("#007bff");
  const [edgeWidth, setEdgeWidth] = useState(2);
  const [showArrows, setShowArrows] = useState(true);
  const [fontFamily, setFontFamily] = useState("Arial");

  const networkRef = useRef(null);

  const handleCellChange = (i, j, value) => {
    const newGraphData = [...graphData];
    newGraphData[i][j] = parseInt(value) || 0;
    setGraphData(newGraphData);
  };

  const addNode = () => {
    const coreNodes = nodes.slice(1, -1);
    const newChar = String.fromCharCode(65 + coreNodes.length);
    const newNodes = ["α", ...coreNodes, newChar, "ω"];
    setNodes(newNodes);

    const newSize = newNodes.length;
    const newGraphData = Array(newSize)
      .fill()
      .map(() => Array(newSize).fill(0));

    for (let i = 0; i < graphData.length; i++) {
      for (let j = 0; j < graphData[i].length; j++) {
        newGraphData[i][j] = graphData[i][j];
      }
    }
    setGraphData(newGraphData);
  };

  const handleSubmit = async (e) => {
    e.preventDefault();

    try {
      const response = await axios.post("http://127.0.0.1:8000/process_data/", {
        graph: graphData,
        nodes: nodes,
        source: "α",
        sink: "ω",
      });

      if (response.data.max_flow !== undefined) {
        setMaxFlow(response.data.max_flow);
        setSteps(response.data.steps || []);
        setResidualGraph(response.data.residual || null);
        setFlows(response.data.flows || null); // 🆕 récupération du flot
      } else {
        setMaxFlow("Erreur : source ou sink invalide.");
        setSteps([]);
        setResidualGraph(null);
        setFlows(null);
      }
    } catch (error) {
      console.error("Erreur lors de l'envoi des données", error);
    }
  };

  const generateGraphData = (capacityResidual, flowMatrix) => {
    const nodeArray = nodes.map((node) => {
      if (node === "α")
        return {
          id: node,
          label: node,
          font: { family: fontFamily },
          color: nodeColor,
          size: nodeSize,
          fixed: true,
          x: -600,
          y: 0,
        };
      if (node === "ω")
        return {
          id: node,
          label: node,
          font: { family: fontFamily },
          color: nodeColor,
          size: nodeSize,
          fixed: true,
          x: 300,
          y: 0,
        };
      return {
        id: node,
        label: node,
        font: { family: fontFamily },
        color: nodeColor,
        size: nodeSize,
      };
    });

    const edgeArray = [];
    for (let i = 0; i < graphData.length; i++) {
      for (let j = 0; j < graphData[i].length; j++) {
        if (graphData[i][j] > 0) {
          const isSaturated =
            capacityResidual &&
            capacityResidual[i] &&
            capacityResidual[i][j] === 0;

          const flowSent =
            flowMatrix && flowMatrix[i][j] > 0 ? flowMatrix[i][j] : 0;

          edgeArray.push({
            from: nodes[i],
            to: nodes[j],
            label: `${flowSent}/${graphData[i][j]}`,
            font: { align: "middle" },
            color: isSaturated ? "red" : edgeColor,
            width: edgeWidth,
            arrows: showArrows ? "to" : undefined,
          });
        }
      }
    }

    return { nodes: nodeArray, edges: edgeArray };
  };

  useEffect(() => {
    const container = networkRef.current;
    const { nodes: visNodes, edges: visEdges } = generateGraphData(
      residualGraph,
      flows
    );
    const data = { nodes: visNodes, edges: visEdges };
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

    new Network(container, data, options);
  }, [
    graphData,
    nodes,
    nodeColor,
    nodeSize,
    edgeColor,
    edgeWidth,
    showArrows,
    fontFamily,
    residualGraph,
    flows,
  ]);

  return (
    <div style={styles.container}>
      <form onSubmit={handleSubmit} style={styles.form}>
        <h3 style={styles.title}>Graph - Saisie des arcs</h3>
        <table style={styles.table}>
          <thead>
            <tr>
              <th></th>
              {nodes.map((node) => (
                <th key={node}>{node}</th>
              ))}
            </tr>
          </thead>
          <tbody>
            {nodes.map((node, i) => (
              <tr key={node}>
                <th>{node}</th>
                {nodes.map((_, j) => (
                  <td key={j}>
                    <input
                      type="number"
                      value={graphData[i][j]}
                      onChange={(e) => handleCellChange(i, j, e.target.value)}
                      style={styles.input}
                    />
                  </td>
                ))}
              </tr>
            ))}
          </tbody>
        </table>

        <div
          style={{
            display: "flex",
            gap: "10px",
            marginTop: "10px",
            flexWrap: "wrap",
          }}
        >
          <button type="button" onClick={addNode} style={styles.button}>
            ➕ Ajouter un Nœud
          </button>
          <button type="submit" style={styles.button}>
            🔁 Lancer le calcul
          </button>
        </div>
      </form>

      {maxFlow !== null && (
        <div style={styles.result}>
          <h2>Flot maximal :</h2>
          <p>{maxFlow}</p>
        </div>
      )}

      {steps.length > 0 && (
        <div style={styles.stepsContainer}>
          <h3>Démarche du calcul :</h3>
          <ol>
            {steps.map((step, idx) => (
              <li key={idx} style={styles.stepItem}>
                <strong>Chemin :</strong> {step.path.join(" → ")} |{" "}
                <strong>Flot :</strong> {step.flow}
              </li>
            ))}
          </ol>
        </div>
      )}

      <div style={styles.graphContainer} ref={networkRef}></div>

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
    maxWidth: "80%",
    margin: "auto",
    backgroundColor: "#e5e5e5",
    borderRadius: "12px",
    boxShadow: "0 0 15px rgba(0,0,0,0.1)",
  },
  form: {
    display: "flex",
    flexDirection: "column",
    gap: "20px",
  },
  table: {
    width: "100%",
    borderCollapse: "collapse",
    marginTop: "10px",
    backgroundColor: "#fff",
    border: "1px solid #ddd",
    boxShadow: "0 2px 6px rgba(0,0,0,0.05)",
  },
  input: {
    padding: "8px",
    borderRadius: "6px",
    border: "1px solid #5dade2",
    fontSize: "14px",
    width: "100%",
    boxSizing: "border-box",
  },
  button: {
    padding: "12px 24px",
    backgroundColor: "#4a00e0",
    color: "#fff",
    border: "none",
    borderRadius: "8px",
    cursor: "pointer",
    fontWeight: "bold",
    marginTop: "10px",
    fontSize: "16px",
    transition: "all 0.3s ease",
    width: "250px",
    textAlign: "center",
  },

  result: {
    marginTop: "30px",
    fontSize: "20px",
    backgroundColor: "#e6ffe6",
    padding: "15px 25px",
    borderRadius: "8px",
    border: "1px solid #b2ffb2",
  },
  stepsContainer: {
    marginTop: "20px",
    backgroundColor: "#fff8dc",
    padding: "15px 20px",
    borderRadius: "8px",
    border: "1px solid #ffe58f",
  },
  stepItem: {
    marginBottom: "8px",
  },
  graphContainer: {
    width: "100%",
    height: "700px",
    marginTop: "40px",
    backgroundColor: "#fff",
    border: "1px solid #ddd",
    borderRadius: "8px",
  },
  title: {
    fontSize: "36px",
    fontWeight: "bold",
    textAlign: "center",
    color: "#4a00e0",
    background: "linear-gradient(to right, #8e2de2, #4a00e0)",
    WebkitBackgroundClip: "text",
    WebkitTextFillColor: "transparent",
    marginBottom: "30px",
    textShadow: "1px 1px 2px rgba(0,0,0,0.1)",
  },
};

export default DataForm;
