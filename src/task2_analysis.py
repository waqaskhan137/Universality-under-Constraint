print("Starting script...")
import json
import networkx as nx
import matplotlib.pyplot as plt
import numpy as np
import os

# --- Configuration ---
DATA_PATH = os.path.join(os.path.dirname(__file__), '../data/pageid_to_pageid.json')
OUTPUT_DIR = os.path.join(os.path.dirname(__file__), '../results_task2')

# Ensure output directory exists
if not os.path.exists(OUTPUT_DIR):
    os.makedirs(OUTPUT_DIR)

def load_graph(filepath):
    """
    Loads the graph from a JSON adjacency list.
    Treats the graph as UNDIRECTED for structural analysis.
    Removes self-loops and isolated nodes to focus on the Giant Component.
    """
    print(f"Loading graph from {filepath}...")
    with open(filepath, 'r') as f:
        adj_data = json.load(f)
    
    # The JSON structure is likely { "page_id": [linked_page_id, ...], ... }
    # keys are strings, values are lists of integers (or strings)
    
    G = nx.Graph()
    
    for node, neighbors in adj_data.items():
        node_int = int(node)
        G.add_node(node_int) # Ensure node exists even if it has no edges (though we prune later)
        for neighbor in neighbors:
            G.add_edge(node_int, int(neighbor))
            
    # Preprocessing
    initial_n = G.number_of_nodes()
    initial_e = G.number_of_edges()
    
    # 1. Remove Self-loops
    G.remove_edges_from(nx.selfloop_edges(G))
    
    # 2. Get Giant Connected Component (GCC)
    # Most real-world analysis focuses on the GCC
    gcc_nodes = max(nx.connected_components(G), key=len)
    G_gcc = G.subgraph(gcc_nodes).copy()
    
    print(f"Original Graph: N={initial_n}, E={initial_e}")
    print(f"Processed GCC: N={G_gcc.number_of_nodes()}, E={G_gcc.number_of_edges()}")
    
    return G_gcc

def analyze_degree_distribution(G):
    """
    Calculates statistics and plots the degree distribution (Log-Log).
    """
    degrees = [d for n, d in G.degree()]
    avg_degree = np.mean(degrees)
    k2 = np.mean([d**2 for d in degrees]) # Second moment <k^2>
    
    print(f"Average Degree <k>: {avg_degree:.4f}")
    print(f"Second Moment <k^2>: {k2:.4f}")
    print(f"Heterogeneity Parameter (<k^2>/<k>^2): {k2 / (avg_degree**2):.4f}")
    
    # Plotting
    plt.figure(figsize=(8, 6))
    
    # Histogram using logarithmic bins for cleaner tail visualization
    # Log-binning is superior to linear binning for power laws
    max_degree = max(degrees)
    min_degree = min(degrees)
    
    # Create log-spaced bins
    bins = np.logspace(np.log10(min_degree), np.log10(max_degree), num=20)
    
    # Calculate histogram
    density, bin_edges = np.histogram(degrees, bins=bins, density=True)
    
    # Plot center of bins
    bin_centers = (bin_edges[:-1] + bin_edges[1:]) / 2
    
    # Filter out zero-count bins for log plot
    valid_idx = density > 0
    plt.loglog(bin_centers[valid_idx], density[valid_idx], 'bo', label='Simple English Wikipedia')
    
    plt.title("Degree Distribution (Log-Log)")
    plt.xlabel("Degree k")
    plt.ylabel("Probability P(k)")
    plt.legend()
    plt.grid(True, which="both", ls="--", alpha=0.5)
    
    plot_path = os.path.join(OUTPUT_DIR, 'degree_distribution_loglog.png')
    plt.savefig(plot_path)
    print(f"Degree distribution plot saved to {plot_path}")

if __name__ == "__main__":
    G = load_graph(DATA_PATH)
    analyze_degree_distribution(G)
