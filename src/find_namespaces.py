import bz2
import xml.etree.ElementTree as ET
import sys

def find_namespaces(file_path):
    """
    Parses a MediaWiki XML dump to find all namespaces and their keys.
    """
    namespaces = {}
    ns_map = {"mw": "http://www.mediawiki.org/xml/export-0.11/"}

    try:
        with bz2.open(file_path, "rt") as f:
            # Use iterparse to avoid loading the whole file into memory.
            # The namespace definitions are in the <siteinfo> block at the start.
            for event, elem in ET.iterparse(f, events=('end',)):
                if elem.tag == f"{{{ns_map['mw']}}}namespace":
                    key = elem.attrib.get('key')
                    name = elem.text
                    if key is not None:
                        # The namespace name can be empty for the main namespace
                        namespaces[int(key)] = name if name else "Main"

                # Stop parsing after the siteinfo block is processed
                if elem.tag == f"{{{ns_map['mw']}}}siteinfo":
                    break

                # Clear the element to free up memory
                elem.clear()

    except FileNotFoundError:
        print(f"Error: The file was not found at {file_path}", file=sys.stderr)
        return None
    except Exception as e:
        print(f"An error occurred: {e}", file=sys.stderr)
        return None

    return namespaces

if __name__ == "__main__":
    file_path = 'data/simplewiki-20250801-pages-articles.xml.bz2'
    namespaces = find_namespaces(file_path)

    if namespaces:
        print("Found the following namespaces:")
        for key, name in sorted(namespaces.items()):
            print(f"  {key}: {name}")

