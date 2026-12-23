import json,re,sys,random,collections,html
sys.path.insert(0,'/home/claude/w/hard'); from items import I
SRC='/home/claude/src'; O=json.load(open('/home/claude/w/hard/base_bank.json')); B=json.load(open('/home/claude/bb/bank/bank.json'))
NM={"WIC":("Craft and Structure","Words in Context"),"TSP":("Craft and Structure","Text Structure and Purpose"),"CTC":("Craft and Structure","Cross-Text Connections"),"CID":("Information and Ideas","Central Ideas and Details"),"COET":("Information and Ideas","Command of Evidence (Textual)"),"COEQ":("Information and Ideas","Command of Evidence (Quantitative)"),"INF":("Information and Ideas","Inferences"),"BND":("Standard English Conventions","Boundaries"),"FSS":("Standard English Conventions","Form, Structure, and Sense"),"TRN":("Expression of Ideas","Transitions"),"RS":("Expression of Ideas","Rhetorical Synthesis")}
DQ={"WIC":"Which choice completes the text with the most logical and precise word or phrase?","INF":"Which choice most logically completes the text?","BND":"Which choice completes the text so that it conforms to the conventions of Standard English?","TRN":"Which choice completes the text with the most logical transition?"}; DQ["FSS"]=DQ["BND"]
BL='<span class="blank" aria-label="blank"></span>'
bank=dict(O)
for k,v in B.items():
    if k not in O and v['sec']=='math': bank[k]=v
nm=len(bank)-len(O); rnd=random.Random(11); L=[]
while len(L)<len(I): L+=rnd.sample('ABCD',4)
for n,((s,sub,t,tr,p,q,c,e,fig),a) in enumerate(zip(I,L)):
    assert len(set(c))==4 and (q or s in DQ) and t in(3,4),sub
    if s=='RS': p='While researching a topic, a student has taken the following notes:<ul>'+''.join('<li>'+x+'</li>' for x in p)+'</ul>'
    assert (s not in('WIC','INF','BND','FSS','TRN')) or p.count('___')==1,sub
    assert not re.search(r'\b(Choice|choice) [A-D]\b|\bfirst choice\b',e),sub
    w=c[1:]; rnd.shuffle(w); j='ABCD'.index(a); ch=w[:j]+[c[0]]+w[j:]; id=f'r{6001+n}'
    v={'id':id,'sec':'rw','domain':NM[s][0],'skill':NM[s][1],'sub':sub,'tier':t,'traps':tr,'answer':a,'stem':q or DQ[s],'passage':p.replace('___',BL),'choices':ch,'explain':e}
    if fig: v['figure']=fig
    bank[id]=v
json.dump(bank,open(SRC+'/bank/bank.json','w'),ensure_ascii=False,separators=(',',':'))
x=open(SRC+'/index.html').read(); m=re.search(r'(<script[^>]*id="cb-bank"[^>]*>)(.*?)(</script>)',x,re.S); meta=json.loads(m[2])
meta['index']=[{'id':v['id'],'sec':v['sec'],'d':v['domain'],'s':v['skill'],'sub':v['sub'],'t':v['tier'],'tr':v['traps'],'spr':0 if v.get('choices') else 1} for v in bank.values()]; meta['n']=len(bank)
x=x[:m.start(2)]+json.dumps(meta,ensure_ascii=False,separators=(',',':')).replace('</','<\\/')+x[m.end(2):]; open(SRC+'/index.html','w').write(x)
print('math +',nm,'rw +',len(I),'bank',len(bank),'site',len(bank)+490+936,collections.Counter(L[:len(I)]))
long=sum(len(c[0])==max(map(len,c)) for _,_,_,_,_,_,c,_,_ in I); short=sum(len(c[0])==min(map(len,c)) for _,_,_,_,_,_,c,_,_ in I); print('right answer longest in',long,'shortest in',short,'of',len(I))
