import networkx as nx
import matplotlib.pyplot as plt
import numpy as np
import json
import os

DATA_PATH = os.path.join(os.path.dirname(__file__), '../data/pageid_to_pageid.json')
OUTPUT_DIR = os.path.join(os.path.dirname(__file__), '../results_task2')

def run_hierarchy_check():
    print("Loading graph...")
    with open(DATA_PATH, 'r') as f:
        adj_data = json.load(f)
    G = nx.Graph()
    for n, nbrs in adj_data.items():
        node = int(n)
        for nbr in nbrs:
            G.add_edge(node, int(nbr))
    
    print("Calculating Approx Clustering...")
    # Use approximate clustering or just sample 10% of nodes if exact is too slow
    # But nx.clustering is usually okay for 200k nodes. Let's try exact but limited to top 5000 degrees to see the trend
    
    degrees = dict(G.degree())
    # Sort nodes by degree
    sorted_nodes = sorted(degrees, key=degrees.get, reverse=True)
    
    # We really want to see the trend for the HUBS (tail), so calculating for everyone is best, 
    # but let's just do a heavy sample to be safe on time.
    sample_nodes = sorted_nodes[:10000] + [n for n in sorted_nodes[10000:] if np.random.random() < 0.1]
    
    print(f"Sampling {len(sample_nodes)} nodes...")
    clustering = nx.clustering(G, nodes=sample_nodes)
    
    degree_to_clustering = {}
    for node, clust in clustering.items():
        deg = degrees[node]
        if deg > 0:
            if deg not in degree_to_clustering:
                degree_to_clustering[deg] = []
            degree_to_clustering[deg].append(clust)
            
    sorted_degrees = sorted(degree_to_clustering.keys())
    avg_clustering = [np.mean(degree_to_clustering[k]) for k in sorted_degrees]
    
    plt.figure(figsize=(8, 6))
    plt.loglog(sorted_degrees, avg_clustering, 'bo', alpha=0.4, label='Simple Wikipedia')
    
    # Reference line C ~ k^-1
    # Find a scaling constant A to make A*k^-1 fit roughly in the middle
    # A = C * k
    # Let's take median k
    mid_idx = len(sorted_degrees) // 2
    k_mid = sorted_degrees[mid_idx]
    c_mid = avg_clustering[mid_idx]
    A = c_mid * k_mid
    
    x_ref = np.linspace(min(sorted_degrees), max(sorted_degrees), 100)
    y_ref = A * x_ref**(-1.0)
    
    plt.loglog(x_ref, y_ref, 'r--', label='Hierarchical ($C \sim k^{-1}$)')
    
    plt.title("Hierarchical Structure: Clustering vs. Degree")
    plt.xlabel("Degree $k$")
    plt.ylabel("Clustering Coefficient $C(k)$")
    plt.legend()
    plt.grid(True, which="both", ls="--", alpha=0.5)
    
    plt.savefig(os.path.join(OUTPUT_DIR, 'hierarchy_plot.png'))
    print("Saved hierarchy_plot.png")

if __name__ == "__main__":
    run_hierarchy_check()
