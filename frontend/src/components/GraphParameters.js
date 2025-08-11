import React from "react";

const GraphParameters = ({
  nodeColor,
  setNodeColor,
  nodeSize,
  setNodeSize,
  edgeColor,
  setEdgeColor,
  edgeWidth,
  setEdgeWidth,
  showArrows,
  setShowArrows,
  fontFamily,
  setFontFamily,
  isMenuOpen,
  setIsMenuOpen,
}) => {
  return (
    <>
      <button
        onClick={() => setIsMenuOpen(!isMenuOpen)}
        style={styles.toggleButton}
      >
        {isMenuOpen ? "❌ Fermer" : "⚙️ Personnaliser"}
      </button>

      {isMenuOpen && (
        <div style={styles.sidebar}>
          <h3>🎨 Personnalisation</h3>
          <div style={styles.inputGroup}>
            <label style={styles.label}>Couleur des Nœuds :</label>
            <input
              type="color"
              value={nodeColor}
              onChange={(e) => setNodeColor(e.target.value)}
              style={styles.input}
            />
          </div>
          <div style={styles.inputGroup}>
            <label style={styles.label}>Taille des Nœuds :</label>
            <input
              type="number"
              value={nodeSize}
              onChange={(e) => setNodeSize(parseInt(e.target.value))}
              style={styles.input}
            />
          </div>
          <div style={styles.inputGroup}>
            <label style={styles.label}>Couleur des Arêtes :</label>
            <input
              type="color"
              value={edgeColor}
              onChange={(e) => setEdgeColor(e.target.value)}
              style={styles.input}
            />
          </div>
          <div style={styles.inputGroup}>
            <label style={styles.label}>Épaisseur des Arêtes :</label>
            <input
              type="number"
              value={edgeWidth}
              min={1}
              max={10}
              onChange={(e) => setEdgeWidth(parseInt(e.target.value))}
              style={styles.input}
            />
          </div>
          <div style={styles.inputGroup}>
            <label style={styles.label}>Afficher Flèches :</label>
            <input
              type="checkbox"
              checked={showArrows}
              onChange={(e) => setShowArrows(e.target.checked)}
              style={styles.input}
            />
          </div>
          <div style={styles.inputGroup}>
            <label style={styles.label}>Police des Nœuds :</label>
            <select
              value={fontFamily}
              onChange={(e) => setFontFamily(e.target.value)}
              style={styles.input}
            >
              <option value="Arial">Arial</option>
              <option value="Courier New">Courier New</option>
              <option value="Verdana">Verdana</option>
            </select>
          </div>
        </div>
      )}
    </>
  );
};

const styles = {
  sidebar: {
    position: "fixed",
    top: "60px",
    right: "10px",
    width: "250px",
    backgroundColor: "#fff",
    border: "1px solid #ccc",
    padding: "20px",
    boxShadow: "-2px 0 5px rgba(0, 0, 0, 0.1)",
    zIndex: 10,
    borderRadius: "10px",
  },
  toggleButton: {
    position: "fixed",
    top: "20px",
    right: "20px",
    padding: "10px",
    backgroundColor: "#28a745",
    color: "#fff",
    border: "none",
    borderRadius: "5px",
    cursor: "pointer",
    zIndex: 11,
  },
  inputGroup: {
    marginBottom: "15px",
  },
  label: {
    fontWeight: "bold",
    display: "block",
    marginBottom: "4px",
  },
  input: {
    width: "100%",
    padding: "5px",
  },
};

export default GraphParameters;
