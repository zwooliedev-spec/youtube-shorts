"""python3 check.py episodes/DATE.json : refuses repeats and texts that do not fit."""
import json,sys,glob,os,re
f=sys.argv[1]; ep=json.load(open(f)); n=lambda s:re.sub(r'[^a-z0-9]','',s.lower())
used={}
for g in glob.glob(os.path.join(os.path.dirname(f) or '.','*.json')):
    if os.path.abspath(g)!=os.path.abspath(f):
        for r in json.load(open(g))['riddles']: used[n(r['q'])]=g; used['a:'+n(r['a'])]=g
icons=json.load(open('.cache/node_modules/@iconify-json/noto/icons.json')); ic=set(icons['icons'])|set(icons.get('aliases',{}))|{'clock','towel','sheep'}
E=[]
if len(ep['riddles'])!=3: E.append('need exactly 3 riddles')
for r in ep['riddles']:
    for k in('q','a'):
        key=n(r['q']) if k=='q' else 'a:'+n(r['a'])
        if key in used: E.append(f"repeat of {used[key]}: {r[k]}")
    if len(r['q'])>75: E.append('question over 75 characters: '+r['q'])
    if len(r['a'])>18: E.append('answer over 18 characters: '+r['a'])
    if len(r['why'])>38: E.append('explanation over 38 characters: '+r['why'])
    if r['art'] not in ic: E.append('unknown picture: '+r['art'])
for k in('title','description','tags'):
    if not ep.get(k): E.append('missing '+k)
if len(ep.get('title',''))>90: E.append('title over 90 characters')
print('\n'.join(E) or 'OK'); sys.exit(bool(E))
