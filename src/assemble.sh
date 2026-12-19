#!/bin/bash
# сборка: css + js + html
set -e
cd "$(dirname "$0")/.."
python3 -I - <<'PY'
s=open('src/base.css').read(); i=s.find('\n/* ============ v2'); s=(s[:i] if i>0 else s)+open('src/extra.css').read()
open('src/base.css','w').write(s); open('site/assets/styles.css','w').write(s)
a=open('site/assets/app.js').read(); x=a.find('  /* ---------- HERO'); y=a.find('  /* ---------- services gallery')
open('site/assets/app.js','w').write(a[:x]+open('src/hero.js').read()+a[y:])
PY
node --check site/assets/app.js
python3 -I src/build.py
