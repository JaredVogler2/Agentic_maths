q="$1"; curl -sS -m 60 "https://export.arxiv.org/api/query?search_query=$q&max_results=${2:-15}&sortBy=submittedDate" | python3 -c "
import sys,re
t=sys.stdin.read()
for e in re.findall(r'<entry>(.*?)</entry>',t,re.S):
  i=re.search(r'<id>(.*?)</id>',e).group(1); ti=' '.join(re.search(r'<title>(.*?)</title>',e,re.S).group(1).split()); p=re.search(r'<published>(.*?)</published>',e).group(1)[:10]
  au=', '.join(re.findall(r'<name>(.*?)</name>',e))
  print(i,p,ti,'|',au[:80])
"
