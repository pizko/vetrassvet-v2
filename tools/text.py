import re,html,sys,os
def clean(s):return ' '.join(html.unescape(re.sub('<[^>]*>',' ',s)).split())
for f in sorted(os.listdir(sys.argv[1])):
  if not f.endswith('.html'):continue
  s=open(os.path.join(sys.argv[1],f),encoding='utf-8',errors='ignore').read()
  t=re.search('<title>(.*?)</title>',s,re.S); d=re.search('name="description" content="([^"]*)"',s)
  s=re.sub(r'<(script|style|noscript)\b.*?</\1>','',s,flags=re.S)
  recs=re.findall(r'<div id="rec(\d+)"[^>]*data-record-type="(\d+)"',s)
  body=clean(s)
  open('text/'+f[:-5]+'.txt','w').write((t[1] if t else '')+'\n'+(d[1] if d else '')+'\n'+body)
  print(f, len(body), (t[1] if t else '')[:80], '|recs', len(recs))
