# Visualise the Ego network for the page “Climate Change”. You should exclude the node
# for “Climate Change” and you should label the nodes. 

import networkx as nx
import json
import matplotlib.pyplot as plt

def create_network(file_path):
    """
    Creates a directed graph from a JSON file containing an adjacency list.
    
    The JSON file is expected to be a dictionary where keys are source page IDs 
    (as strings) and values are lists of target page IDs (as integers).
    
    Args:
        file_path (str): Path to the JSON file.
        
    Returns:
        nx.DiGraph: A directed graph representing the network.
    """
    with open(file_path, 'r') as f:
        data = json.load(f)
    
    G = nx.DiGraph()
    
    for source_id, target_ids in data.items():
        source_int = int(source_id)
        G.add_node(source_int)
        for target_id in target_ids:
            G.add_edge(source_int, target_id)
            
    return G

def load_titles(file_path):
    """
    Loads the mapping from page ID to title.
    """
    with open(file_path, 'r') as f:
        data = json.load(f)
    return data

def find_page_id(titles, target_title):
    """
    Finds the page ID for a given title (case-insensitive).
    """
    target_lower = target_title.lower()
    for page_id, title in titles.items():
        if title.lower() == target_lower:
            return page_id
    return None

def main():
    network_file = 'data/pageid_to_pageid.json'
    titles_file = 'data/pageid_to_title.json'
    
    print("Loading network...")
    G = create_network(network_file)
    
    print("Loading titles...")
    titles = load_titles(titles_file)
    
    target_title = "Climate Change"
    center_node_id_str = find_page_id(titles, target_title)
    
    if center_node_id_str is None:
        print(f"Error: Page '{target_title}' not found.")
        return

    center_node_id = int(center_node_id_str)
    center_node_title = titles[center_node_id_str]
    
    print(f"Creating ego network for '{center_node_title}' (ID: {center_node_id})...")
    
    if center_node_id not in G:
        print(f"Error: Node {center_node_id} not found in the network.")
        return

    # Create ego network with radius 1
    ego_G = nx.ego_graph(G, center_node_id, radius=1)
    
    print(f"Ego network has {ego_G.number_of_nodes()} nodes and {ego_G.number_of_edges()} edges.")
    
    # Remove the center node
    ego_G.remove_node(center_node_id)
    print(f"After removing center node, network has {ego_G.number_of_nodes()} nodes and {ego_G.number_of_edges()} edges.")
    
    # Prepare labels
    labels = {}
    for node_id in ego_G.nodes():
        labels[node_id] = titles.get(str(node_id), str(node_id))
        
    # Visualize
    plt.figure(figsize=(12, 12))
    # Use spring layout for better visualization
    pos = nx.spring_layout(ego_G, k=0.5, iterations=50)
    
    nx.draw_networkx_nodes(ego_G, pos, node_size=100, node_color='skyblue', alpha=0.8)
    nx.draw_networkx_edges(ego_G, pos, alpha=0.3, edge_color='gray', arrows=True)
    nx.draw_networkx_labels(ego_G, pos, labels=labels, font_size=8, font_color='black')
    
    plt.title(f"Ego Network of '{center_node_title}' (Center Removed)")
    plt.axis('off')
    
    output_file = 'climate_change_ego_network.png'
    plt.savefig(output_file, dpi=300, bbox_inches='tight')
    print(f"Visualization saved to {output_file}")

if __name__ == "__main__":
    main()