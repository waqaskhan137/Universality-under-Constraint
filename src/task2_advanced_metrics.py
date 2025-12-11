import networkx as nx
import matplotlib.pyplot as plt
import numpy as np
import json
import os

# --- Configuration ---
DATA_PATH = os.path.join(os.path.dirname(__file__), '../data/pageid_to_pageid.json')
OUTPUT_DIR = os.path.join(os.path.dirname(__file__), '../results_task2')

def load_graph(filepath):
    print(f"Loading graph from {filepath}...")
    with open(filepath, 'r') as f:
        adj_data = json.load(f)
    
    G = nx.Graph()
    for node, neighbors in adj_data.items():
        node_int = int(node)
        for neighbor in neighbors:
            G.add_edge(node_int, int(neighbor))
            
    G.remove_edges_from(nx.selfloop_edges(G))
    gcc_nodes = max(nx.connected_components(G), key=len)
    return G.subgraph(gcc_nodes).copy()

def calculate_advanced_metrics(G):
    print("Calculating advanced metrics...")
    
    # 1. Degree Assortativity
    # Measures if high degree nodes connect to other high degree nodes
    r = nx.degree_assortativity_coefficient(G)
    print(f"Degree Assortativity (r): {r:.4f}")
    
    # 2. Epidemic Threshold (Theoretical)
    # lambda_c = <k> / <k^2>
    degrees = [d for n, d in G.degree()]
    k_avg = np.mean(degrees)
    k2_avg = np.mean([d**2 for d in degrees])
    lambda_c = k_avg / k2_avg
    print(f"Epidemic Threshold (lambda_c): {lambda_c:.6f}")
    print(f"Inverse Threshold (<k^2>/<k>): {k2_avg/k_avg:.4f}")
    
    # 3. Path Length Estimation (Small World)
    # Full calculation is O(N^2), too slow. We sample.
    print("Estimating Average Path Length (sampling 500 nodes)...")
    path_lengths = []
    sample_nodes = np.random.choice(list(G.nodes()), 500, replace=False)
    for start_node in sample_nodes:
        # Calculate shortest paths from this node to all others
        lengths = nx.single_source_shortest_path_length(G, start_node)
        path_lengths.extend(lengths.values())
    
    avg_path_len_est = np.mean(path_lengths)
    print(f"Estimated Avg Path Length (L): {avg_path_len_est:.4f}")
    
    # Theoretical Random Graph Path Length: L ~ ln(N) / ln(<k>)
    N = G.number_of_nodes()
    L_random = np.log(N) / np.log(k_avg)
    print(f"Theoretical Random Graph L: {L_random:.4f}")

    return degrees

def plot_clustering_vs_degree(G):
    print("Calculating Clustering vs Degree C(k)...")
    # This checks for Hierarchical Structure (Ravasz-Barabasi)
    # If C(k) ~ k^-1, the network is hierarchical.
    
    # Sampling for speed (clustering is expensive)
    # We'll compute exact local clustering for all nodes since it's feasible for 270k nodes in reasonable time
    # (nx.clustering is relatively optimized)
    clustering = nx.clustering(G)
    degrees = dict(G.degree())
    
    # Binning by degree
    k_vals = []
    c_vals = []
    
    # Group clustering coefficients by degree
    degree_to_clustering = {}
    for node, clust in clustering.items():
        deg = degrees[node]
        if deg > 0:
            if deg not in degree_to_clustering:
                degree_to_clustering[deg] = []
            degree_to_clustering[deg].append(clust)
            
    # Calculate average C for each degree k
    sorted_degrees = sorted(degree_to_clustering.keys())
    avg_clustering = [np.mean(degree_to_clustering[k]) for k in sorted_degrees]
    
    # Plot
    plt.figure(figsize=(8, 6))
    plt.loglog(sorted_degrees, avg_clustering, 'bo', alpha=0.6, label='Wiki Data')
    
    # Fit a line C ~ k^-1 for visual comparison
    # We fit log(C) = -1 * log(k) + b
    # Just plotting the k^-1 slope line for reference
    x_ref = np.array(sorted_degrees)
    y_ref = 10 * x_ref**(-1.0) # Arbitrary scaling to align visually
    plt.loglog(x_ref, y_ref, 'r--', label='Hierarchical Scaling ($k^{-1}$)')
    
    plt.title("Hierarchical Structure: Clustering vs. Degree")
    plt.xlabel("Degree k")
    plt.ylabel("Average Clustering Coefficient C(k)")
    plt.legend()
    plt.grid(True, which="both", ls="--", alpha=0.5)
    
    output_path = os.path.join(OUTPUT_DIR, 'hierarchy_plot.png')
    plt.savefig(output_path)
    print(f"Hierarchy plot saved to {output_path}")

if __name__ == "__main__":
    G = load_graph(DATA_PATH)
    calculate_advanced_metrics(G)
    plot_clustering_vs_degree(G)
