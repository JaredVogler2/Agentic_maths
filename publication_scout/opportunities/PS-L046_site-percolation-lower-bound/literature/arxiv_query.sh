#!/bin/sh
# arXiv API searches used for the PS-L046 novelty gate (2026-10-03). Usage: sh arxiv_query.sh > arxiv_results.txt
q(){ echo "### $1"; curl -sS -m 60 "https://export.arxiv.org/api/query?search_query=$1&max_results=60&sortBy=submittedDate" | python3 -c "
import sys,re
t=sys.stdin.read()
for e in t.split('<entry>')[1:]:
  ti=' '.join(re.search(r'<title>(.*?)</title>',e,re.S).group(1).split()); pd=re.search(r'<published>(.*?)</published>',e).group(1)[:10]; i=re.search(r'<id>(.*?)</id>',e).group(1).split('/abs/')[-1]
  print(pd,i,ti)"; sleep 3; }
q 'abs:%22site+percolation%22+AND+abs:%22square+lattice%22+AND+abs:%22lower+bound%22'
q 'abs:%22critical+probability%22+AND+abs:%22site+percolation%22+AND+abs:bound'
q 'abs:%22percolation+threshold%22+AND+abs:rigorous+AND+abs:bound'
q 'abs:%22substitution+method%22+AND+abs:percolation'
q 'abs:%22matching+lattice%22+AND+abs:percolation'
q 'abs:percolation+AND+abs:%22computer-assisted%22'
q 'abs:%221-independent%22+AND+abs:percolation'
q 'abs:%22Menshikov%22+AND+abs:percolation+AND+abs:bound'
q 'abs:%22percolation%22+AND+abs:%22lower+bounds%22+AND+abs:%22critical+probabilit%22'
q 'abs:%22site+percolation%22+AND+abs:%22threshold%22+AND+abs:%22bounds%22+AND+abs:lattice'
