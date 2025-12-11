import networkx as nx
import matplotlib.pyplot as plt
import numpy as np
import json
import os
import random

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
    G_gcc = G.subgraph(gcc_nodes).copy()
    print(f"Graph Loaded: N={G_gcc.number_of_nodes()}, E={G_gcc.number_of_edges()}")
    return G_gcc

def plot_assortativity_profile(G):
    print("Calculating Assortativity Profile k_nn(k)...")
    # Average neighbor degree for each node
    knn = nx.average_neighbor_degree(G)
    
    # Group by degree k
    k_to_knn = {}
    degrees = dict(G.degree())
    
    for node, k_val in degrees.items():
        knn_val = knn[node]
        if k_val not in k_to_knn:
            k_to_knn[k_val] = []
        k_to_knn[k_val].append(knn_val)
        
    # Average knn for each k
    sorted_k = sorted(k_to_knn.keys())
    avg_knn = [np.mean(k_to_knn[k]) for k in sorted_k]
    
    plt.figure(figsize=(8, 6))
    plt.loglog(sorted_k, avg_knn, 'bo', alpha=0.5, markersize=4, label='Simple Wikipedia')
    
    plt.title("Assortativity Profile: Neighbor Degree vs. Node Degree")
    plt.xlabel("Node Degree $k$")
    plt.ylabel("Avg. Neighbor Degree $k_{nn}(k)$")
    plt.grid(True, which="both", ls="--", alpha=0.5)
    plt.legend()
    
    output_path = os.path.join(OUTPUT_DIR, 'assortativity_profile.png')
    plt.savefig(output_path)
    print(f"Saved {output_path}")

def plot_path_length_distribution(G):
    print("Sampling Path Lengths (N=1000 sources)...")
    # Full APSP is too slow. We sample 1000 random nodes and compute paths to ALL other nodes.
    # This gives ~270 million paths, which is a very good sample.
    
    sources = random.sample(list(G.nodes()), 1000)
    all_lengths = []
    
    for source in sources:
        lengths = nx.single_source_shortest_path_length(G, source)
        # lengths is a dict {target: dist}
        all_lengths.extend(lengths.values())
        
    print(f"Collected {len(all_lengths)} path lengths.")
    
    plt.figure(figsize=(8, 6))
    # Discrete histogram for integers
    bins = np.arange(0, max(all_lengths) + 2) - 0.5
    plt.hist(all_lengths, bins=bins, density=True, color='green', alpha=0.7, edgecolor='black')
    
    plt.title("Shortest Path Length Distribution (Sampled)")
    plt.xlabel("Path Length $d$")
    plt.ylabel("Probability $P(d)$")
    plt.grid(True, alpha=0.3)
    
    output_path = os.path.join(OUTPUT_DIR, 'path_length_dist.png')
    plt.savefig(output_path)
    print(f"Saved {output_path}")

def plot_community_size_distribution(G):
    print("Detecting Communities (Louvain)...")
    communities = nx.community.louvain_communities(G, seed=42)
    sizes = [len(c) for c in communities]
    
    print(f"Found {len(communities)} communities.")
    
    # Log-Log Histogram
    plt.figure(figsize=(8, 6))
    
    # Log bins
    min_size = min(sizes)
    max_size = max(sizes)
    bins = np.logspace(np.log10(min_size), np.log10(max_size), num=15)
    
    density, bin_edges = np.histogram(sizes, bins=bins, density=True)
    bin_centers = (bin_edges[:-1] + bin_edges[1:]) / 2
    
    valid_idx = density > 0
    plt.loglog(bin_centers[valid_idx], density[valid_idx], 'rs', markersize=8, label='Community Sizes')
    
    plt.title("Community Size Distribution")
    plt.xlabel("Community Size $s$")
    plt.ylabel("Probability $P(s)$")
    plt.grid(True, which="both", ls="--", alpha=0.5)
    plt.legend()
    
    output_path = os.path.join(OUTPUT_DIR, 'community_size_dist.png')
    plt.savefig(output_path)
    print(f"Saved {output_path}")

def main():
    G = load_graph(DATA_PATH)
    
    plot_assortativity_profile(G)
    plot_path_length_distribution(G)
    plot_community_size_distribution(G)

if __name__ == "__main__":
    main()
