import networkx as nx
import json
import os

DATA_PATH = os.path.join(os.path.dirname(__file__), '../data/pageid_to_pageid.json')
TITLES_PATH = os.path.join(os.path.dirname(__file__), '../data/pageid_to_title.json')
OUTPUT_FILE = os.path.join(os.path.dirname(__file__), '../results_task2/community_report.txt')

def run_community_detection():
    print("Loading graph...")
    with open(DATA_PATH, 'r') as f:
        adj = json.load(f)
    
    G = nx.Graph()
    for u, neighbors in adj.items():
        for v in neighbors:
            G.add_edge(int(u), int(v))
            
    # Load Titles for labelling
    print("Loading titles...")
    with open(TITLES_PATH, 'r') as f:
        titles = json.load(f)
        titles = {int(k): v for k,v in titles.items()}

    print(f"Running Louvain Community Detection on N={G.number_of_nodes()}...")
    # nx.community.louvain_communities returns a list of sets
    communities = nx.community.louvain_communities(G, seed=42)
    
    print(f"Detected {len(communities)} communities.")
    
    # Calculate Modularity
    print("Calculating Modularity...")
    modularity = nx.community.modularity(G, communities)
    print(f"Global Modularity Q: {modularity:.4f}")
    
    # Analyze Top Communities
    communities = sorted(communities, key=len, reverse=True)
    
    report_lines = []
    report_lines.append(f"Global Modularity Q: {modularity:.4f}")
    report_lines.append(f"Total Communities: {len(communities)}")
    report_lines.append("-" * 30)
    
    print("Analyzing Top 5 Communities...")
    for i, comm in enumerate(communities[:5]):
        size = len(comm)
        # Find the 'Hub' of this community (node with highest degree WITHIN the graph)
        hub_node = max(comm, key=lambda n: G.degree(n))
        
        # Get top 5 hubs to better describe the topic
        top_hubs = sorted(list(comm), key=lambda n: G.degree(n), reverse=True)[:5]
        hub_labels = [titles.get(n, str(n)) for n in top_hubs]
        
        line = f"Community {i+1}: Size={size} ({size/G.number_of_nodes()*100:.1f}%) | Top Hubs: {', '.join(hub_labels)}"
        report_lines.append(line)
        print(line)
        
    with open(OUTPUT_FILE, 'w') as f:
        f.write('\n'.join(report_lines))
    print(f"Community report saved to {OUTPUT_FILE}")

if __name__ == "__main__":
    run_community_detection()