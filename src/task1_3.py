# Find the title of the page with the largest degree.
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

def find_largest_degree_page():
    G = create_network()
    
    print("Calculating degrees...")
    # Get the node with the maximum degree
    # degree returns (node, degree) pairs
    max_node, max_degree = max(G.degree, key=lambda x: x[1])
    
    print(f"Node with largest degree: {max_node} (Degree: {max_degree})")
    
    print("Loading pageid_to_title...")
    with open('data/pageid_to_title.json', 'r') as f:
        pageid_to_title = json.load(f)
        
    # Convert max_node to string because keys in json are strings
    title = pageid_to_title.get(str(max_node), "Unknown Title")
    
    print(f"Title of the page with the largest degree: {title}")

if __name__ == "__main__":
    find_largest_degree_page()
 

