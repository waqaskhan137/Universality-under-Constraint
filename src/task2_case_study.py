import networkx as nx
import matplotlib.pyplot as plt
import json
import os

# --- Configuration ---
DATA_PATH_ADJ = os.path.join(os.path.dirname(__file__), '../data/pageid_to_pageid.json')
DATA_PATH_TITLES = os.path.join(os.path.dirname(__file__), '../data/pageid_to_title.json')
OUTPUT_DIR = os.path.join(os.path.dirname(__file__), '../results_task2')
TARGET_NODE_ID = 66788 # Climate change

def load_graph_and_titles():
    print("Loading graph data...")
    with open(DATA_PATH_ADJ, 'r') as f:
        adj_data = json.load(f)
    
    G = nx.Graph()
    for node, neighbors in adj_data.items():
        node_int = int(node)
        for neighbor in neighbors:
            G.add_edge(node_int, int(neighbor))
            
    print("Loading titles...")
    with open(DATA_PATH_TITLES, 'r') as f:
        titles = json.load(f)
        # Convert keys to int for easier lookup
        titles = {int(k): v for k, v in titles.items()}
        
    return G, titles

def analyze_ego_network(G, titles, center_id):
    if center_id not in G:
        print(f"Error: Node {center_id} not found in graph.")
        return

    print(f"Extracting Ego Network for '{titles.get(center_id, 'Unknown')}' ({center_id})...")
    
    # Create Ego Graph (Radius 1)
    ego_G = nx.ego_graph(G, center_id, radius=1)
    
    n_ego = ego_G.number_of_nodes()
    e_ego = ego_G.number_of_edges()
    density = nx.density(ego_G)
    clustering = nx.average_clustering(ego_G)
    
    print(f"--- Ego Network Stats ---")
    print(f"Nodes: {n_ego}")
    print(f"Edges: {e_ego}")
    print(f"Density: {density:.4f}")
    print(f"Avg Clustering Coeff: {clustering:.4f}")
    
    # Visualization
    plt.figure(figsize=(12, 12))
    pos = nx.spring_layout(ego_G, k=0.15, seed=42)
    
    # Draw edges
    nx.draw_networkx_edges(ego_G, pos, alpha=0.3, edge_color='gray')
    
    # Draw nodes (Center vs Neighbors)
    node_colors = ['red' if n == center_id else 'skyblue' for n in ego_G.nodes()]
    node_sizes = [300 if n == center_id else 50 for n in ego_G.nodes()]
    
    nx.draw_networkx_nodes(ego_G, pos, node_color=node_colors, node_size=node_sizes)
    
    # Labels (Only for high degree neighbors to avoid clutter)
    labels = {}
    degrees = dict(ego_G.degree())
    top_neighbors = sorted(degrees, key=degrees.get, reverse=True)[:15]
    
    for n in top_neighbors:
        if n in titles:
            labels[n] = titles[n]
    
    # Always label the center
    labels[center_id] = titles.get(center_id, "Climate Change")
    
    nx.draw_networkx_labels(ego_G, pos, labels, font_size=8, font_color='black')
    
    plt.title(f"Semantic Map: 'Climate Change' Ego Network\n(N={n_ego}, Local Clustering={clustering:.2f})")
    plt.axis('off')
    
    output_path = os.path.join(OUTPUT_DIR, 'climate_change_ego_map.png')
    plt.savefig(output_path, dpi=300)
    print(f"Semantic Map saved to {output_path}")

if __name__ == "__main__":
    G, titles = load_graph_and_titles()
    analyze_ego_network(G, titles, TARGET_NODE_ID)
