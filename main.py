import networkx as nx
import matplotlib.pyplot as plt
import tkinter as tk
from tkinter import messagebox, filedialog
import json
import time
from fpdf import FPDF

# Création du graphe orienté
G = nx.DiGraph()

# Fonction pour ajouter une arête
def ajouter_arete():
    noeud_depart = entry_depart.get()
    noeud_fin = entry_arrivee.get()
    capacite = entry_capacite.get()

    if not (noeud_depart and noeud_fin and capacite.isdigit()):
        messagebox.showerror("Erreur", "Veuillez entrer des valeurs valides.")
        return

    G.add_edge(noeud_depart, noeud_fin, capacity=int(capacite))
    messagebox.showinfo("Succès", f"Arête ajoutée : {noeud_depart} → {noeud_fin} ({capacite})")

# Fonction pour modifier une arête
def modifier_arete():
    noeud_depart = entry_depart.get()
    noeud_fin = entry_arrivee.get()
    capacite = entry_capacite.get()

    if (noeud_depart, noeud_fin) in G.edges and capacite.isdigit():
        G[noeud_depart][noeud_fin]['capacity'] = int(capacite)
        messagebox.showinfo("Succès", f"Arête modifiée : {noeud_depart} → {noeud_fin} ({capacite})")
    else:
        messagebox.showerror("Erreur", "L'arête n'existe pas ou entrée invalide.")

# Fonction pour supprimer une arête
def supprimer_arete():
    noeud_depart = entry_depart.get()
    noeud_fin = entry_arrivee.get()

    if (noeud_depart, noeud_fin) in G.edges:
        G.remove_edge(noeud_depart, noeud_fin)
        messagebox.showinfo("Succès", f"Arête supprimée : {noeud_depart} → {noeud_fin}")
    else:
        messagebox.showerror("Erreur", "L'arête n'existe pas.")

# Fonction pour afficher le graphe
def afficher_graphe():
    pos = nx.spring_layout(G)
    nx.draw(G, pos, with_labels=True, node_color='lightblue', edge_color='gray')
    
    edge_labels = {(u, v): d["capacity"] for u, v, d in G.edges(data=True)}
    nx.draw_networkx_edge_labels(G, pos, edge_labels=edge_labels)

    plt.show()

# Animation du flot maximum
def animer_flot(source, puits, flow_dict):
    pos = nx.spring_layout(G)
    plt.ion()  # Mode interactif activé

    for step in range(1, 11):  # Animation en 10 étapes
        plt.clf()
        nx.draw(G, pos, with_labels=True, node_color='lightblue', edge_color='gray')

        flow_labels = {
            (u, v): f"{int(flow_dict[u][v] * step / 10)}/{G[u][v]['capacity']}" 
            for u, v in G.edges
        }
        nx.draw_networkx_edge_labels(G, pos, edge_labels=flow_labels)

        plt.pause(0.5)  # Pause pour animation

    plt.ioff()
    plt.show()

# Fonction pour calculer le flot maximum
def calculer_flot():
    source = entry_source.get()
    puits = entry_puits.get()

    if source not in G.nodes or puits not in G.nodes:
        messagebox.showerror("Erreur", "Source ou puits invalide.")
        return

    flow_value, flow_dict = nx.maximum_flow(G, source, puits)
    animer_flot(source, puits, flow_dict)

    messagebox.showinfo("Résultat", f"Flot maximum : {flow_value}")

# Fonction pour afficher les statistiques du flot
def afficher_statistiques():
    source = entry_source.get()
    puits = entry_puits.get()

    if source not in G.nodes or puits not in G.nodes:
        messagebox.showerror("Erreur", "Source ou puits invalide.")
        return

    flow_value, flow_dict = nx.maximum_flow(G, source, puits)

    capacite_totale = sum(G[u][v]["capacity"] for u, v in G.edges)
    capacite_utilisee = sum(flow_dict[u][v] for u, v in G.edges)
    capacite_restante = capacite_totale - capacite_utilisee

    stats = f"""Flot maximum : {flow_value}
Capacité totale : {capacite_totale}
Capacité utilisée : {capacite_utilisee}
Capacité restante : {capacite_restante}"""

    messagebox.showinfo("Statistiques", stats)

# Fonction pour exporter un rapport en PDF
def exporter_pdf():
    fichier = filedialog.asksaveasfilename(defaultextension=".pdf", filetypes=[("PDF files", "*.pdf")])

    if fichier:
        source = entry_source.get()
        puits = entry_puits.get()
        flow_value, flow_dict = nx.maximum_flow(G, source, puits)
        capacite_totale = sum(G[u][v]["capacity"] for u, v in G.edges)
        capacite_utilisee = sum(flow_dict[u][v] for u, v in G.edges)
        capacite_restante = capacite_totale - capacite_utilisee

        pdf = FPDF()
        pdf.add_page()
        pdf.set_font("Arial", size=12)

        pdf.cell(200, 10, "Rapport de Flot Maximum", ln=True, align='C')
        pdf.ln(10)
        pdf.cell(200, 10, f"Flot maximum : {flow_value}", ln=True)
        pdf.cell(200, 10, f"Capacité totale : {capacite_totale}", ln=True)
        pdf.cell(200, 10, f"Capacité utilisée : {capacite_utilisee}", ln=True)
        pdf.cell(200, 10, f"Capacité restante : {capacite_restante}", ln=True)

        pdf.ln(10)
        pdf.cell(200, 10, "Flots par arête :", ln=True)
        for u, v in G.edges:
            pdf.cell(200, 10, f"{u} -> {v} : {flow_dict[u][v]}/{G[u][v]['capacity']}", ln=True)

        pdf.output(fichier)
        messagebox.showinfo("Succès", "Rapport exporté en PDF avec succès.")

# Création de l'interface graphique
root = tk.Tk()
root.title("Algorithme de Ford-Fulkerson")

# Champs pour les arêtes
tk.Label(root, text="Nœud de départ :").grid(row=0, column=0)
entry_depart = tk.Entry(root)
entry_depart.grid(row=0, column=1)

tk.Label(root, text="Nœud d'arrivée :").grid(row=1, column=0)
entry_arrivee = tk.Entry(root)
entry_arrivee.grid(row=1, column=1)

tk.Label(root, text="Capacité :").grid(row=2, column=0)
entry_capacite = tk.Entry(root)
entry_capacite.grid(row=2, column=1)

tk.Button(root, text="Ajouter Arête", command=ajouter_arete).grid(row=3, column=0)
tk.Button(root, text="Modifier Arête", command=modifier_arete).grid(row=3, column=1)
tk.Button(root, text="Supprimer Arête", command=supprimer_arete).grid(row=3, column=2)

# Champs pour calcul du flot
tk.Label(root, text="Source :").grid(row=4, column=0)
entry_source = tk.Entry(root)
entry_source.grid(row=4, column=1)

tk.Label(root, text="Puits :").grid(row=5, column=0)
entry_puits = tk.Entry(root)
entry_puits.grid(row=5, column=1)

tk.Button(root, text="Calculer Flot Max", command=calculer_flot).grid(row=6, column=0)
tk.Button(root, text="Afficher Statistiques", command=afficher_statistiques).grid(row=6, column=1)
tk.Button(root, text="Exporter en PDF", command=exporter_pdf).grid(row=6, column=2)

# Lancer l'interface graphique
root.mainloop()