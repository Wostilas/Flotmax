import React from "react";
import DataForm from "./components/DataForm";
import "./App.css";

function App() {
  return (
    <div className="app-shell">
      <header className="topbar">
        <a className="brand" href="/" aria-label="Flotmax, accueil">
          <span className="brand-mark" aria-hidden="true">F</span>
          <span className="brand-name">flot<span>max</span></span>
        </a>
        <div className="topbar-meta">
          <span className="status-dot" />
          <span>Outil de recherche opérationnelle</span>
        </div>
      </header>

      <main className="main-content">
        <section className="hero">
          <div className="hero-copy">
            <div className="eyebrow"><span /> OPTIMISATION DES RÉSEAUX</div>
            <h1>Calcul du <span>flot maximal</span></h1>
            <p>Modélisez votre réseau, définissez les capacités et visualisez le flux optimal entre une source et un puits.</p>
          </div>
          <div className="hero-visual" aria-hidden="true">
            <div className="hero-node node-a">α</div>
            <div className="hero-edge edge-one" />
            <div className="hero-edge edge-two" />
            <div className="hero-node node-b">A</div>
            <div className="hero-node node-c">ω</div>
            <span className="hero-flow flow-one">12</span>
            <span className="hero-flow flow-two">8</span>
          </div>
        </section>

        <DataForm />
      </main>

      <footer className="site-footer">
        <span>FLOTMAX <span className="footer-separator">/</span> Recherche opérationnelle</span>
        <span>Analyse de réseaux · Optimisation combinatoire</span>
      </footer>
    </div>
  );
}

export default App;
