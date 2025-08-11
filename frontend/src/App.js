import React from "react";
import DataForm from "./components/DataForm";

function App() {
  const styles = {
    title: {
      fontSize: "36px",
      fontWeight: "bold",
      textAlign: "center",
      color: "#4a00e0", // Violet élégant
      background: "linear-gradient(to right, #8e2de2, #4a00e0)",
      WebkitBackgroundClip: "text",
      WebkitTextFillColor: "transparent",
      marginBottom: "30px",
      textShadow: "1px 1px 2px rgba(0,0,0,0.1)",
    },
  }
  return (
    <div className="App">
      <h1 style={styles.title}>Recherche Opérationnelle – Flot Maximal</h1>
      <DataForm />
    </div>

  );
}

export default App;
