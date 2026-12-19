import re,html,json,sys
def clean(s):return ' '.join(html.unescape(re.sub('<[^>]*>',' ',s)).split())
s=open(sys.argv[1],encoding='utf-8').read()
groups=[]
for g in s.split('class="t-section__title')[1:]:
 rows=[]
 for col in g.split('class="t812__col ')[1:]:
  h=re.search('t812__col-header[^>]*>(.*?)</div>',col,re.S)
  prefix=clean(h[1])+' · ' if h and clean(h[1]) else ''
  rows.extend((prefix+a,b) for a,b in re.findall('pricelist-item__title [^>]+>(.*?)</div>.*?pricelist-item__price [^>]+>(.*?)</div>',col,re.S))
 if rows:groups.append([clean(g.split('>',1)[1].split('</div>')[0]),[[clean(a).replace('терпевта','терапевта'),clean(b)] for a,b in rows]])
json.dump(groups,open(sys.argv[2],'w'),ensure_ascii=False,indent=0)
for t,r in groups: print(len(r),t)
