import json,re,subprocess,random,collections
from new import N,RW,IDEA
S='/home/claude/src/'; B=json.load(open(S+'bank/bank.json')); V=json.load(open('/home/claude/w/rev/verdict.json')); F=json.load(open('fixed.json'))
if len(B)!=2036: B=json.load(open('bank_before.json'))
else: json.dump(B,open('bank_before.json','w'),ensure_ascii=False,separators=(',',':'))
assert len(B)==2036 and set(V)==set(B)
def tex(L):
    o=subprocess.run(['node','/home/claude/bb/tools/qgen/tex.js'],input=json.dumps(L),capture_output=True,text=True,check=True).stdout; return json.loads(o)
def setmath(T):
    T=[t.replace(r'\$','\ue000') for t in T]; M=sorted({m for t in T for m in re.findall(r'\$(.+?)\$',t)}); H=dict(zip(M,tex(M)))
    return [re.sub(r'\$(.+?)\$',lambda m:H[m[1]],t).replace('\ue000','$') for t in T]
new={}
for k,q in B.items():
    if V[k]: q=dict(q); q['tier']=V[k]; new[k]=q
T=[];W=[]
for k,r in F.items():
    for f in('stem','explain'): T.append(r[f]); W.append((k,f,None))
    for i,c in enumerate(r.get('choices') or []): T.append(c); W.append((k,'choices',i))
for (k,f,i),h in zip(W,setmath(T)):
    if i is None: new[k][f]=h
    else: new[k]['choices']=list(new[k]['choices']); new[k]['choices'][i]=h
rnd=random.Random(4)
def add(id,dom,x,sec):
    s,sub,t,tr,stem,c,acc,ex=x; q={'id':id,'sec':sec,'domain':dom,'skill':s,'sub':sub,'tier':t,'traps':tr}
    if c:
        c=list(c); r=c[0]; rnd.shuffle(c); q['answer']='ABCD'[c.index(r)]
    else: q['answer']=acc[0]; q['accept']=acc
    q['stem']=stem; q['explain']=ex
    if c: q['choices']=c
    parts=setmath([stem,ex]+(c or [])); q['stem'],q['explain']=parts[:2]
    if c: q['choices']=parts[2:]
    new[id]=q
for i,x in enumerate(N): add('m%d'%(6401+i),"Geometry and Trigonometry" if 'triang' in x[0] else "Problem-Solving and Data Analysis",x,'math')
d,s,sub,t,tr,p,c,e=RW; r=c[0]; c=c[1:]+[r]; c=[c[0],c[3],c[1],c[2]]
new['r6063']={'id':'r6063','sec':'rw','domain':d,'skill':s,'sub':sub,'tier':t,'traps':tr,'answer':'ABCD'[c.index(r)],'stem':'Which choice most logically completes the text?','passage':p.replace('___','<span class="blank" aria-label="blank"></span>'),'choices':c,'explain':e}
O=[k for k in new if k[0]=='m']+[k for k in new if k[0]=='r']; new={k:new[k] for k in O}
dump=lambda o,f:json.dump(o,open(f,'w'),ensure_ascii=False,separators=(',',':'))
dump(new,S+'bank/bank.json'); dump({k:q for k,q in B.items() if not V[k]},S+'bank/retired.json')
x=open(S+'index.html').read(); m=re.search(r'(<script[^>]*id="cb-bank"[^>]*>)(.*?)(</script>)',x,re.S); meta=json.loads(m[2])
meta['index']=[{'id':v['id'],'sec':v['sec'],'d':v['domain'],'s':v['skill'],'sub':v['sub'],'t':v['tier'],'tr':v['traps'],'spr':0 if v.get('choices') else 1} for v in new.values()]; meta['n']=len(new)
old=collections.defaultdict(lambda:[[],[]])
for k,q in B.items():
    if not V[k]: old[q['skill']][0 if q.get('choices') else 1].append(k)
meta['old']=old
x=x[:m.start(2)]+json.dumps(meta,ensure_ascii=False,separators=(',',':')).replace('</','<\\/')+x[m.end(2):]
def rep(a,b,n=1):
    global x
    if b in x and a not in x: return
    assert x.count(a)==n,(x.count(a),a); x=x.replace(a,b)
rep('BANKMETA.index.forEach(x => { BIDX[x.id] = x; });','BANKMETA.index.forEach(x => { BIDX[x.id] = x; });\n/* questions cut from the bank: old answers to them still count toward each skill, but they are never served again */\nconst RIDX = {}; for(const s in BANKMETA.old || {}) BANKMETA.old[s].forEach((l, spr) => l.forEach(id => { RIDX[id] = {id, s, t:1, spr}; }));')
rep('const x = BIDX[ref.n]; if(x) ev.push','const x = BIDX[ref.n] || RIDX[ref.n]; if(x) ev.push')
rep('for(const id in log){ const x = BIDX[id]; if(!x) continue;','for(const id in log){ const x = BIDX[id] || RIDX[id]; if(!x) continue;')
rep('''.then(j => { items = j; const w = waiters;''','''.then(j => usedCut() ? fetch("bank/retired.json").then(r => r.ok ? r.json() : {}).catch(() => ({})).then(o => Object.assign(o, j)) : j)
      .then(j => { items = j; const w = waiters;''')
rep('  let items = null, loading = null, waiters = [];','''  let items = null, loading = null, waiters = [];
  /* a saved set or report may still hold a question that was cut */
  const usedCut = () => { try{ return (JSON.stringify([S.attempts, S.session]).match(/"[mr]\\d{4}"/g) || []).some(q => RIDX[q.slice(1, -1)]); }catch(e){ return true; } };''')
rep('{1:"Hard", 2:"Harder", 3:"Hardest", 4:"Extreme"}','{1:"Medium", 2:"Medium", 3:"Hard", 4:"Extreme"}')
rep('[1, 2, 3, 4].map(i => "<i" + (i <= t','[2, 3, 4].map(i => "<i" + (i <= t')
rep('[1, "Hard"], [2, "Harder"], [3, "Hardest"], [4, "Extreme"]','[2, "Medium"], [3, "Hard"], [4, "Extreme"]')
rep('Each is labeled Hard, Harder, Hardest or Extreme.','Each is labeled Medium, Hard or Extreme.')
rep('questions written to be harder than the tests: "','questions: "')
rep('draws only from Hardest and Extreme questions','draws only from Hard and Extreme questions')
rep(' Hardest and Extreme questions in this section',' Hard and Extreme questions in this section')
rep('estimated chance on a Harder bank question','estimated chance on a Medium bank question')
rep('estimated chance on a Harder question in that skill','estimated chance on a Medium question in that skill')
rep('70% chance on a Harder question','70% chance on a Medium question')
rep('Questions harder than the tests, none of them repeated from the tests, up to an Extreme level built to make test day feel easy.','Questions from Medium to Extreme, none of them repeated from the tests.')
rep('<h2>Harder questions, aimed at your misses</h2><p class="fine">A bank harder than the tests. ','<h2>Questions aimed at your misses</h2><p class="fine">From Medium to Extreme. ')
rep('" harder questions, and <a href=\\"#concepts\\">','" bank questions, and <a href=\\"#concepts\\">')
open(S+'index.html','w').write(x)
# saved filter from before: level 1 no longer exists
# lesson text
f=S+'bank/concepts/right-triangle-trig.json'; c=json.load(open(f)); c['idea']=setmath([IDEA])[0]; dump(c,f)
# landing pages
g=S+'tools/build_pages.py'; y=open(g).read()
def r2(a,b):
    global y
    if a not in y and b in y: return
    assert a in y,a; y=y.replace(a,b)
r2('TIERS = {1: "Hard", 2: "Harder", 3: "Hardest", 4: "Extreme"}','TIERS = {2: "Medium", 3: "Hard", 4: "Extreme"}')
r2('''            return "Math only. Past anything on the real test, on purpose."\n''','''            return str(r) + " Reading and Writing, " + str(m) + " Math. Past the real test, on purpose."\n''')
r2('Four levels of hard','Three levels'); r2(' questions written to be harder than the five tests: ',' questions: ')
r2(' original questions written to be harder than the test, with every trap explained.',' original questions, from Medium to Extreme, with every trap explained.')
r2('628 original SAT questions written to be harder than the real test, across','628 original SAT questions, from Medium to Extreme, across')
r2('Hard SAT Practice Questions: 628-Question Bank With Explanations','Hard SAT Practice Questions: Free Bank With Explanations')
r2('bank of 628 hard questions','bank of 628 questions'); r2('So the bank’s Math questions are written so that','So the bank’s harder Math questions are written so that')
open(g,'w').write(y)
for p in('sat-guide/index.html','tools/content/guide.html'):
    z=open(S+p).read(); print(p,re.findall(r'[^.>]*(?:harder|Hardest|Harder)[^.<]*',z))
print(len(new),collections.Counter((q['sec'],q['tier']) for q in new.values()),'total',len(new)+490+936, collections.Counter(q['skill'] for q in new.values()).most_common()[-4:])
