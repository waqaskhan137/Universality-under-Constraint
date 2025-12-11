import networkx as nx
import matplotlib.pyplot as plt
import numpy as np
import random
import csv
import os
import json
import time

# --- Configuration ---
DATA_PATH = os.path.join(os.path.dirname(__file__), '../data/pageid_to_pageid.json')
OUTPUT_DIR = os.path.join(os.path.dirname(__file__), '../results_task2')
RESULTS_CSV = os.path.join(OUTPUT_DIR, 'robustness_data.csv')

def load_graph(filepath):
    """
    Loads the graph and returns the Giant Connected Component.
    (Duplicated from task2_analysis.py for standalone execution)
    """
    print(f"Loading graph from {filepath}...")
    with open(filepath, 'r') as f:
        adj_data = json.load(f)
    
    G = nx.Graph()
    for node, neighbors in adj_data.items():
        node_int = int(node)
        G.add_node(node_int)
        for neighbor in neighbors:
            G.add_edge(node_int, int(neighbor))
            
    G.remove_edges_from(nx.selfloop_edges(G))
    gcc_nodes = max(nx.connected_components(G), key=len)
    G_gcc = G.subgraph(gcc_nodes).copy()
    print(f"Graph Loaded: N={G_gcc.number_of_nodes()}, E={G_gcc.number_of_edges()}")
    return G_gcc

def generate_null_model(N, avg_degree):
    """
    Generates an Erdos-Renyi graph with similar N and average degree.
    """
    print(f"Generating Null Model (ER) with N={N} and <k>={avg_degree:.2f}...")
    # p = <k> / (N-1)
    p = avg_degree / (N - 1)
    
    # fast_gnp_random_graph is optimized for large graphs
    G_null = nx.fast_gnp_random_graph(N, p, seed=42)
    print("Null Model Generated.")
    return G_null

def simulate_attack(G, strategy='random', steps=20):
    """
    Simulates node removal and tracks the size of the Giant Component.
    
    Args:
        G: The networkx graph.
        strategy: 'random' or 'targeted' (degree-based).
        steps: Number of removal steps (we remove 5% total in increments).
    
    Returns:
        fractions_removed: List of f values.
        gcc_sizes: List of S values (normalized GCC size).
    """
    print(f"Starting simulation: {strategy} attack...")
    G_sim = G.copy()
    N = G.number_of_nodes()
    
    # Setup removal list
    if strategy == 'targeted':
        # Sort nodes by degree (descending)
        nodes_to_remove = sorted(G_sim.nodes(), key=lambda n: G_sim.degree(n), reverse=True)
    else:
        nodes_to_remove = list(G_sim.nodes())
        random.shuffle(nodes_to_remove)
    
    # We will remove up to 5% of nodes, recording every 0.25%
    # This resolution is sufficient to see the collapse of scale-free networks
    max_removal_fraction = 0.05
    nodes_per_step = int(N * (max_removal_fraction / steps))
    
    fractions_removed = [0.0]
    gcc_sizes = [1.0] # Normalized to initial size
    
    initial_gcc_size = len(max(nx.connected_components(G_sim), key=len))
    
    for i in range(steps):
        # Determine chunk to remove
        start_idx = i * nodes_per_step
        end_idx = (i + 1) * nodes_per_step
        chunk = nodes_to_remove[start_idx:end_idx]
        
        G_sim.remove_nodes_from(chunk)
        
        # Calculate new GCC size
        if G_sim.number_of_nodes() > 0:
            current_gcc = len(max(nx.connected_components(G_sim), key=len))
        else:
            current_gcc = 0
            
        fraction_removed = (end_idx) / N
        normalized_size = current_gcc / initial_gcc_size
        
        fractions_removed.append(fraction_removed)
        gcc_sizes.append(normalized_size)
        
        print(f"  Step {i+1}/{steps}: f={fraction_removed:.4f}, S={normalized_size:.4f}")
        
    return fractions_removed, gcc_sizes

def run_simulation():
    # 1. Load Real Graph
    G_wiki = load_graph(DATA_PATH)
    
    # 2. Generate Null Model
    avg_k = 2 * G_wiki.number_of_edges() / G_wiki.number_of_nodes()
    G_null = generate_null_model(G_wiki.number_of_nodes(), avg_k)
    
    # 3. Run Simulations
    # A. Wikipedia - Random
    f_wiki_rnd, s_wiki_rnd = simulate_attack(G_wiki, 'random')
    
    # B. Wikipedia - Targeted
    f_wiki_tgt, s_wiki_tgt = simulate_attack(G_wiki, 'targeted')
    
    # C. Null Model - Random (Theoretical check: should be robust)
    f_null_rnd, s_null_rnd = simulate_attack(G_null, 'random')
    
    # D. Null Model - Targeted (Theoretical check: should be robust, no hubs)
    f_null_tgt, s_null_tgt = simulate_attack(G_null, 'targeted')
    
    # 4. Save Data
    with open(RESULTS_CSV, 'w', newline='') as f:
        writer = csv.writer(f)
        writer.writerow(['fraction_removed', 'wiki_random', 'wiki_targeted', 'null_random', 'null_targeted'])
        for i in range(len(f_wiki_rnd)):
            writer.writerow([
                f_wiki_rnd[i], 
                s_wiki_rnd[i], 
                s_wiki_tgt[i], 
                s_null_rnd[i], 
                s_null_tgt[i]
            ])
    print(f"Results saved to {RESULTS_CSV}")
    
    # 5. Plot
    plt.figure(figsize=(10, 7))
    plt.plot(f_wiki_rnd, s_wiki_rnd, 'b-o', label='Wikipedia (Random Failure)')
    plt.plot(f_wiki_tgt, s_wiki_tgt, 'b--s', label='Wikipedia (Targeted Attack)')
    plt.plot(f_null_rnd, s_null_rnd, 'r-o', alpha=0.5, label='Null Model (Random)')
    plt.plot(f_null_tgt, s_null_tgt, 'r--s', alpha=0.5, label='Null Model (Targeted)')
    
    plt.title("Network Robustness: Simple English Wikipedia vs. Random Graph")
    plt.xlabel("Fraction of Nodes Removed (f)")
    plt.ylabel("Size of Giant Component (S)")
    plt.legend()
    plt.grid(True)
    plt.savefig(os.path.join(OUTPUT_DIR, 'robustness_plot.png'))
    print("Plot saved.")

if __name__ == "__main__":
    run_simulation()
