import re,subprocess,json
S='/home/claude/src/'; b=json.load(open(S+'bank/bank.json')); rw=sum(q['sec']=='rw' for q in b.values()); m=len(b)-rw
for p in('tools/content/guide.html',):
    z=open(S+p).read()
    z=re.sub(r'The bank holds [\d,]+ questions written to be harder than the tests: \d+ in Reading and Writing and [\d,]+ in Math',f'The bank holds {len(b):,} questions: {rw} in Reading and Writing and {m} in Math',z)
    for a,c in(('Each is labeled Hard, Harder, Hardest or Extreme.','Each is labeled Medium, Hard or Extreme.'),('draws only from Hardest and Extreme questions','draws only from Hard and Extreme questions'),('estimated chance on a Harder bank question','estimated chance on a Medium bank question'),('estimated chance on a Harder question','estimated chance on a Medium question')): z=z.replace(a,c)
    print(re.findall(r'[^.>]{0,60}(?:Harder|Hardest)[^.<]{0,60}',z)); open(S+p,'w').write(z)
x=open(S+'index.html').read(); a='list:store.get("cb:bqlist"), typed:""};'
if 'l.ids = l.ids.filter(q => BIDX[q])' not in x:
    assert x.count(a)==1; x=x.replace(a,a+'\n{ const l = S.bq.list; if(l && l.ids){ l.ids = l.ids.filter(q => BIDX[q]); if(!l.ids.length) S.bq.list = null; } }'); open(S+'index.html','w').write(x)
pv=open(S+'privacy/index.html').read()
print(subprocess.run(['python3','tools/build_pages.py'],cwd=S,capture_output=True,text=True)); open(S+'privacy/index.html','w').write(pv)
