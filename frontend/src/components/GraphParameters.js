import React from "react";

const GraphParameters = ({
  nodeColor, setNodeColor, nodeSize, setNodeSize,
  edgeColor, setEdgeColor, edgeWidth, setEdgeWidth,
  showArrows, setShowArrows, fontFamily, setFontFamily,
  isMenuOpen, setIsMenuOpen,
}) => {
  return (
    <section className="graph-settings">
      <button
        type="button"
        className="settings-toggle"
        aria-expanded={isMenuOpen}
        onClick={() => setIsMenuOpen(!isMenuOpen)}
      >
        <span>⚙ Personnaliser l’affichage du graphe</span>
        <span>{isMenuOpen ? "Masquer les options ↑" : "Afficher les options ↓"}</span>
      </button>

      {isMenuOpen && (
        <div className="settings-content">
          <label className="setting-field">
            Couleur des nœuds
            <input type="color" value={nodeColor} onChange={(e) => setNodeColor(e.target.value)} />
          </label>
          <label className="setting-field">
            Taille des nœuds
            <input type="number" min="5" max="40" value={nodeSize} onChange={(e) => setNodeSize(Math.max(5, Math.min(40, Number(e.target.value) || 5)))} />
          </label>
          <label className="setting-field">
            Couleur des arcs
            <input type="color" value={edgeColor} onChange={(e) => setEdgeColor(e.target.value)} />
          </label>
          <label className="setting-field">
            Épaisseur des arcs
            <input type="number" min="1" max="10" value={edgeWidth} onChange={(e) => setEdgeWidth(Math.max(1, Math.min(10, Number(e.target.value) || 1)))} />
          </label>
          <label className="setting-field">
            Police des nœuds
            <select value={fontFamily} onChange={(e) => setFontFamily(e.target.value)}>
              <option value="Arial">Arial</option>
              <option value="Courier New">Courier New</option>
              <option value="Verdana">Verdana</option>
            </select>
          </label>
          <label className="setting-check">
            <input type="checkbox" checked={showArrows} onChange={(e) => setShowArrows(e.target.checked)} />
            Afficher les flèches de direction
          </label>
        </div>
      )}
    </section>
  );
};

export default GraphParameters;
