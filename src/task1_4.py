# Plot the degree distribution
import json
import networkx as nx
import matplotlib.pyplot as plt
import collections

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

def plot_degree_distribution():
    G = create_network()
    
    print("Calculating degrees...")
    degrees = [d for n, d in G.degree()]
    
    print("Plotting degree distribution...")
    degree_counts = collections.Counter(degrees)
    x, y = zip(*sorted(degree_counts.items()))

    plt.figure(figsize=(10, 6))
    plt.loglog(x, y, 'b.', markersize=5, alpha=0.6)
    plt.title("Degree Distribution (Log-Log)")
    plt.xlabel("Degree")
    plt.ylabel("Frequency")
    plt.grid(True, which="both", ls="-", alpha=0.2)
    
    output_file = "degree_distribution.png"
    plt.savefig(output_file)
    print(f"Plot saved to {output_file}")

if __name__ == "__main__":
    plot_degree_distribution()

