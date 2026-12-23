import json,re,sys,glob,hashlib,random,time,os,copy
sys.path[:0]=['/home/claude/w/tests','/home/claude/w/cut']; os.chdir('/home/claude/w/cut')
import ma,pad,rw; from apply_tex import setmath
S='/home/claude/src/'; O='/home/claude/marginsat/'
D=json.load(open(glob.glob('/home/claude/w/tests/orig.json')[0]))
FREE=copy.deepcopy(D['free']); UNTIL=int(sys.argv[1]) if len(sys.argv)>1 else int(time.time()*1000)
BL='\u00a0<span class="blank" aria-label="blank"></span>'
def slot(i): t,m,n=i[1:].split('.'); return next(q for q in FREE[t][m] if q['n']==int(n))
rnd=random.Random(9); changed=set()
def order(q,choices):
    r=choices[0]; w=choices[1:]; rnd.shuffle(w); j='ABCD'.index(q['answer']); return w[:j]+[r]+w[j:]
esc=lambda s:s
for i,v in rw.R.items():
    q=slot(i); p=v['passage'].replace(' ___',BL)
    p=re.sub(r'^___',BL.strip('\u00a0'),p).replace('___',BL.strip('\u00a0'))
    q['passage']=p; q['stem']=v['stem']; q['choices']=order(q,v['choices']); q['explain']=v['explain']
    for k in('figure','figTop'): q.pop(k,None)
    if v['figure']: q['figure']=v['figure']; q['figTop']=True
    changed.add(i)
for i,v in ma.X.items():
    q=slot(i); parts=setmath([v['stem'],v['explain']]+(v['choices'] or []))
    q['stem'],q['explain']=parts[:2]
    if v['choices']: q['choices']=order(q,parts[2:])
    else: q['answer']=v['accept'][0]; q['accept']=v['accept']
    if not v['keep']: q.pop('figure',None); q.pop('figTop',None)
    changed.add(i)
def ap(html,t):
    # keep curly or straight apostrophes consistent with the choice
    t=t.replace("'", '’') if '’' in html else t
    m=re.search(r'([.”]|</[a-z]+>)?$',html); 
    return html[:-1]+t+html[-1] if html[-1] in '.”' else html+t
for i,l,*t in pad.P:
    q=slot(i); j='ABCD'.index(l); t=t[0]; assert l!=q['answer']; q['choices']=list(q['choices']); q['choices'][j]=t[1:] if t[0]=='=' else ap(q['choices'][j],t); changed.add(i)
arch={t:{} for t in FREE}; nmod=0
for t in FREE:
    for m in FREE[t]:
        L=[]
        if m in D['archive'].get(t,{}): L.append(D['archive'][t][m])
        if any(c.startswith(f'T{t}.{m}.') for c in changed): L.append({'until':UNTIL,'qs':D['free'][t][m]}); nmod+=1
        if L: arch[t][m]=L
dump=lambda o:json.dumps(o,ensure_ascii=False,separators=(',',':'))
a=dump(arch); ah='data/archive.%s.json'%hashlib.md5(a.encode()).hexdigest()[:10]
new={'free':FREE,'locked':D['locked'],'meta':D['meta'],'ver':UNTIL,'old':ah}
n=dump(new); nh='data/tests.%s.json'%hashlib.md5(n.encode()).hexdigest()[:10]
for f in glob.glob(S+'data/*.json'): os.remove(f)
open(S+ah,'w').write(a); open(S+nh,'w').write(n)
x=open(S+'index.html').read(); x=re.sub(r'data/tests\.[0-9a-f]+\.json',nh,x)
def rep(a,b,c=1):
    global x
    if b in x: return
    assert x.count(a)==c,(x.count(a),a); x=x.replace(a,b)
rep('''  function archived(a,k){ const r = a && a.results && a.results[k], A = DATA.archive && DATA.archive[a.test]; return !!(r && A && A[k] && (r.submittedAt || a.createdAt || 0) < A[k].until); }
  function qs(test,k,a){ return a && archived(a,k) ? DATA.archive[test][k].qs : TESTDATA[test][k]; }''',
'''  /* questions get revised. An attempt keeps the questions it was taken with: a.ver says which, or the dates do for older ones */
  function oldV(test,k,a){ const L = a && DATA.archive && DATA.archive[test] && DATA.archive[test][k]; if(!L) return null;
    const r = a.results && a.results[k]; if(a.results && !r) return null; const w = a.ver || (r && r.submittedAt) || a.createdAt || 0;
    return L.find(v => w < v.until) || null; }
  function archived(a,k){ return !!(a && oldV(a.test,k,a)); }
  function qs(test,k,a){ const v = oldV(test,k,a); return v ? v.qs : TESTDATA[test][k]; }''')
rep('Q = qs(test,k), r = {answers','Q = qs(test,k,S.session), r = {answers')
rep('Q = qs(s.test,k);','Q = qs(s.test,k,s);',3) if 'Q = qs(s.test,k);' in x else None
rep('q = qs(s.test,k)[m.cur]','q = qs(s.test,k,s)[m.cur]')
rep('breakRemaining:600, calc:{}','breakRemaining:600, ver:DATA.ver, calc:{}')
rep('modules:s.queue.filter(x => x !== "BREAK"), createdAt:s.createdAt,','modules:s.queue.filter(x => x !== "BREAK"), createdAt:s.createdAt, ver:s.ver || s.createdAt,',2)
rep('return {start, resume, discard, examView, examActive, click, input, key, escape, saveSession, stopTimer, snap, after, leave, syncCalc, qs, archived,','return {start, resume, discard, examView, examActive, click, input, key, escape, saveSession, stopTimer, snap, after, leave, syncCalc, qs, oldV, archived,')
rep('function findQ(ref){ if(ref.t === "B") return Bank.get(ref.n); const m = TESTDATA[ref.t] && TESTDATA[ref.t][ref.k];','function findQ(ref, a){ if(ref.t === "B") return Bank.get(ref.n); const v = a && Exam.oldV(ref.t, ref.k, {ver:a.ver || a.createdAt}), m = v ? v.qs : TESTDATA[ref.t] && TESTDATA[ref.t][ref.k];')
rep('if(ref.t === "B") return; const q = findQ(ref); if(!q) return;','if(ref.t === "B" || Exam.oldV(ref.t, ref.k, {ver:a.ver || a.createdAt})) return; const q = findQ(ref); if(!q) return;')
rep('function drillData(items, key){ return {[key]: items.map((ref, i) => Object.assign(clone(findQ(ref)),','function drillData(items, key, a){ return {[key]: items.map((ref, i) => Object.assign(clone(findQ(ref, a)),')
rep('const fill = (t, items, key) => {','const fill = (t, items, key, a) => {'); rep('items.every(r => findQ(r))){ TESTDATA[t] = drillData(items, key); changed = true; }','items.every(r => findQ(r, a))){ TESTDATA[t] = drillData(items, key, a); changed = true; }')
rep('fill(a.test, a.items, a.modules[0]);','fill(a.test, a.items, a.modules[0], a);'); rep('fill(S.session.test, S.session.items, S.session.queue[0]);','fill(S.session.test, S.session.items, S.session.queue[0], S.session);')
rep('''.then(function(d){ window.__MARGIN_DATA = d; started = true; window.__marginApp(); })''',
'''.then(function(d){
        /* anyone with work from before the last revision also needs the questions they saw */
        var need = false;
        try{ need = ((localStorage.getItem("cb:attempts") || "") + (localStorage.getItem("cb:session") || "")).replace(/\\s/g, "").match(/"createdAt":\\d+/g).some(function(m){ return +m.slice(12) < d.ver; }); }catch(e){}
        return need ? fetch(d.old).then(function(r){ if(!r.ok) throw new Error(r.status); return r.json(); }).then(function(o){ d.archive = o; return d; }) : d;
      })
      .then(function(d){ window.__MARGIN_DATA = d; started = true; window.__marginApp(); })''')
open(S+'index.html','w').write(x)
json.dump(sorted(changed),open('/home/claude/w/tests/changed.json','w'))
print(len(changed),'changed in',nmod,'modules',nh,ah,len(n)//1000,'KB',len(a)//1000,'KB')
