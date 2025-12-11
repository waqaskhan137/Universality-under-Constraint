import json
import os

DATA_PATH = os.path.join(os.path.dirname(__file__), '../data/pageid_to_title.json')

def find_page_id(target_title):
    print(f"Searching for '{target_title}' in {DATA_PATH}...")
    with open(DATA_PATH, 'r') as f:
        data = json.load(f)
        
    target_lower = target_title.lower()
    
    found = False
    for pid, title in data.items():
        if title.lower() == target_lower:
            print(f"Found EXACT match: ID={pid}, Title='{title}'")
            found = True
            return pid
            
    if not found:
        print("No exact match found. Searching for partial matches...")
        for pid, title in data.items():
            if target_lower in title.lower():
                print(f"Partial match: ID={pid}, Title='{title}'")

if __name__ == "__main__":
    find_page_id("Climate change")
