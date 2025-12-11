#  Compute the number of components and the number of nodes and edges in the largest
# connected component.
import json
import networkx as nx

def create_network():
    print("Loading data...")
    # The data structure of 'data/pageid_to_pageid.json' is a dictionary (JSON object) where:
    # - Keys are strings representing the source Page IDs.
    # - Values are lists of integers, where each integer is a target Page ID that the source page links to.
    # This represents an adjacency list of the network.
    with open('data/pageid_to_pageid.json', 'r') as f:
        data = json.load(f)
    
    print("Creating graph...")
    G = nx.Graph()
    
    # The keys are strings in the JSON, but values are ints. 
    #keeping types consistent. 
    for source, targets in data.items():
        u = int(source)
        for v in targets:
            G.add_edge(u, v)
            
    return G

def analyze_components():
    G = create_network()
    
    print("Calculating connected components...")
    # Get number of connected components
    num_components = nx.number_connected_components(G)
    print(f"Number of connected components: {num_components}")
    
    print("Finding largest connected component...")
    # Get the largest connected component
    largest_cc_nodes = max(nx.connected_components(G), key=len)
    largest_cc = G.subgraph(largest_cc_nodes).copy()
    
    print(f"Number of nodes in largest connected component: {largest_cc.number_of_nodes()}")
    print(f"Number of edges in largest connected component: {largest_cc.number_of_edges()}")

if __name__ == "__main__":
    analyze_components()


