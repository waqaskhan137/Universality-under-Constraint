# NB - For the following questions you should treat the graph as undirected e.g. in networkx
# G = nx.Graph()
# 2. Using networkx or otherwise, use the pageid_to_pageid.json file to create a network and
# compute the number of nodes and edges.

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

if __name__ == "__main__":
    G = create_network()
    print(f"Number of nodes: {G.number_of_nodes()}")
    print(f"Number of edges: {G.number_of_edges()}")


