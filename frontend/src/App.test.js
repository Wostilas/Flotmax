import { render, screen } from "@testing-library/react";
import App from "./App";

test("renders the Flotmax max-flow workspace", () => {
  render(<App />);
  expect(screen.getByRole("heading", { name: /calcul du flot maximal/i })).toBeInTheDocument();
  expect(screen.getByRole("heading", { name: /matrice des capacités/i })).toBeInTheDocument();
  expect(screen.getByRole("button", { name: /calculer le flot maximal/i })).toBeInTheDocument();
});
