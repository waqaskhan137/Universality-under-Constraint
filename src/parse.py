import ast
import xml.etree.ElementTree as ET
import json
from collections import defaultdict
import gzip
from tqdm import tqdm
import bz2

file_root = 'data/simplewiki-20250801'

page_id_to_link_id = defaultdict(list)
with gzip.open(file_root+"-pagelinks.sql.gz", "rt") as f:
	for line in tqdm(f, total=488, desc="Reading pagelinks"):
		if line[:6] =='INSERT':# INTO `pagelinks` VALUES':
			values = line.split()[4].rstrip(';')
			data_list = ast.literal_eval(f"[{values}]")
			for d in data_list:
				if d[1] == 0:
					page_id_to_link_id[ d[0] ].append( d[2] )

with open('data/pageid_to_linkid.json', 'w') as outfile: json.dump(page_id_to_link_id, outfile, ensure_ascii=False)
print("Wrote pageid_to_linkid")

link_id_to_title = {}
with gzip.open(file_root+"-linktarget.sql.gz", "rt") as f:
	for line in tqdm(f, total=142, desc="Reading linktarget"):
		if line[:6] =='INSERT': # INTO `linktarget` VALUES':
			values = line.split()[4].rstrip(';')
			data_list = ast.literal_eval(f"[{values}]")
			for d in data_list:
				if d[1] == 0:
					link_id_to_title[d[0]] = d[2]
with open('data/linkid_to_title.json', 'w') as outfile: json.dump(link_id_to_title,outfile, ensure_ascii=False )
print("Wrote linkid_to_title");


page_id_to_title = {}
title_to_page_id = {}
title_to_canonical_title = {}
ns = {"mw": "http://www.mediawiki.org/xml/export-0.11/"}
with bz2.open(file_root + "-pages-articles.xml.bz2", "rt") as f:
	for event, elem in tqdm( ET.iterparse(f, events=("end",)), total=8915454, desc="Reading articles"):
		if elem.tag == f"{{{ns['mw']}}}page": 
			wiki_ns = int(elem.findtext("mw:ns", namespaces=ns))
			if wiki_ns != 0 : continue
			title = elem.findtext("mw:title", namespaces=ns)
			page_id = int( elem.findtext("mw:id", namespaces=ns) )
			redirect_elem = elem.find("mw:redirect", namespaces=ns)
			redirect_title = redirect_elem.attrib["title"] if redirect_elem is not None else None
			if redirect_title:
				title_to_canonical_title[title] = redirect_title

			page_id_to_title[page_id] = title
			title_to_page_id[title] = page_id

			elem.clear()

with open('data/Project Data-20251006/pageid_to_title.json', 'w') as outfile: json.dump(page_id_to_title, outfile, ensure_ascii=False)
with open('data/title_to_pageid.json', 'w') as outfile: json.dump(title_to_page_id,outfile, ensure_ascii=False )
with open('data/title_to_canonicaltitle.json', 'w') as outfile: json.dump(title_to_canonical_title,outfile, ensure_ascii=False )

print("Parsed article titles")

with open('data/pageid_to_linkid.json', 'r') as infile: page_id_to_link_id = json.load(infile)
with open('data/linkid_to_title.json', 'r') as infile: link_id_to_title = json.load(infile)
with open('data/Project Data-20251006/pageid_to_title.json', 'r') as infile: page_id_to_title = json.load(infile)
with open('data/title_to_pageid.json', 'r') as infile: title_to_page_id = json.load(infile)
with open('data/title_to_canonicaltitle.json', 'r') as infile: title_to_canonical_title = json.load(infile)

page_id_to_page_id = defaultdict(list)
for page_id, links in page_id_to_link_id.items():
	page_id = str(page_id)
	page_title = page_id_to_title[page_id]

	redirect = False
	if page_title in title_to_canonical_title: #links on redirect page are counted with the canonical page links
		continue	#not looking for links on redirect pages
		
	

	for link_id in links:
		link_id = str(link_id)
		if link_id not in link_id_to_title: continue  #not in namespace 0

		link_title = link_id_to_title[ str(link_id) ].replace('_', ' ')

		if link_title in title_to_page_id:

			if link_title in title_to_canonical_title:
				link_title = title_to_canonical_title[ link_title ]
				if link_title == page_title: continue

			if link_title in title_to_page_id: #otherwise link to a ns !=0 page so skip it
				page_id_to_page_id[ page_id ].append( int( title_to_page_id[link_title] ) )


#remove repeats			
for page_id in page_id_to_page_id: page_id_to_page_id[page_id] = list(set(page_id_to_page_id[page_id]))

with open('data/Project Data-20251006/pageid_to_pageid.json', 'w') as outfile: json.dump(dict(page_id_to_page_id), outfile, ensure_ascii=False, indent=2)
print("Built page to page network");
