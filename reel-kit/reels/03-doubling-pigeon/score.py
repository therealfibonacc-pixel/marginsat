import mido,numpy as np,subprocess
T0=1.9;TPQ=960
# eighth-notes per second, one entry per doubling: gears shift at 32 and at 512
rate=[4]*4+[6]*4+[8]*4;tm=[T0]
for r in rate:
    for i in range(r):tm.append(tm[-1]+1/r)
def at(e):e0=int(e);return tm[e0]+(e-e0)*(tm[min(e0+1,len(tm)-1)]-tm[e0]) if e0<len(tm)-1 else tm[-1]+(e-len(tm)+1)/8
_=None
A=[0,2,3,5,7,3,7,_, 6,2,6,_,5,1,5,_, 0,2,3,5,7,3,7,12, 10,7,3,7,10,_,_,_]
B=[7,9,11,12,14,11,14,_, 15,11,15,_,14,11,14,_, 7,9,11,12,14,11,14,_, 15,11,15,_,14,11,14,_]
Z=[0,2,3,5,7,3,7,12]
mel=A+B+Z
ch=[(0,3,7)]*2+[(-1,2,6),(1,5,8)]+[(0,3,7)]*2+[(3,7,10),(3,7,10)]+[(-5,-1,2)]*2+[(-2,3,7),(-5,-1,2)]+[(-5,-1,2)]*2+[(-2,3,7),(-5,-1,2)]+[(0,3,7)]*2
ev=[]  # (time,chan,note,vel,dur)
def n(c,t,p,v,d):ev.append((t,c,int(p),int(min(127,v)),d))
root=47
PR={0:45,1:70,2:71,3:48,4:61,5:56,6:52,7:58,8:73,10:47,11:55}
for e,m in enumerate(mel):
    t=at(e);d=at(e+1)-t;ph=0 if e<16 else 1 if e<40 else 2;long=2 if e+1<len(mel) and mel[e+1] is None else 1
    if m is not None:
        L=d*long*.8;acc=10 if e%4==0 else 0
        n(1,t,root+m,(74,84,88)[ph]+acc,L);n(0,t,root+m,(92,96,90)[ph]+acc,L);n(0,t,root+12+m,(60,90,90)[ph]+acc,L)
        if ph>=1:n(2,t,root+12+m,80+acc,L);n(8,t,root+24+m,58+acc,L)
        if ph==2:
            n(3,t,root+24+m,104+acc,L);n(3,t,root+12+m,104+acc,L);n(4,t,root+12+m,96+acc,L);n(5,t,root+24+m,84+acc,L)
            if e>=56:n(3,t,root+36+m,104,L);n(7,t,root+m,100,L)
for q in range(len(mel)//2):
    e=q*2;t=at(e);d=at(e+1)-t;ph=0 if e<16 else 1 if e<40 else 2;c=ch[min(e//4,len(ch)-1)]
    b=root-12+(c[0] if q%2==0 else c[2]-12 if c[2]>4 else c[2]);n(0,t,b,(72,90,96)[ph],d*.7)
    for x in c:n(0,at(e+1),root+12+x,(44,62,70)[ph],d*.5)
    if ph>=1:n(10,t,root-12+c[0]%12-(12 if c[0]%12>7 else 0),(0,76,108)[ph],d);n(9,at(e+1),38,(0,34,70)[ph],.1)
    if ph==2:
        n(9,t,36,104,.1)
        for x in c:n(4,at(e+1),root+x,78,d*.6)
        if q%4==0:n(9,t,49,82+(e-40),1.2)
        if q%4==2:n(9,t,57,64,.8)
        for x in c:n(6,t,root+12+x,58+(e-40),d*2)
# the room fills: a tremolo smear that climbs, then is cut dead
for i in range(26):
    t=13.9+i*.02
    for k,x in enumerate((0,3,7,12)):n(3,t,root+12+x+i//3,96+i,.03);n(4,t,root+x+i//3,90+i,.03)
    n(10,t,root-12,100,.05)
for x in(0,7,12,15,19,24):n(4,13.9,root+x,118,.5);n(5,13.9,root+12+x,112,.5);n(6,13.9,root+12+x,112,.5)
n(9,13.9,49,127,.6);n(9,13.9,57,127,.6)
# shatter hit
TB=17.1
for x in(0,3,6,12,15,18,24):n(11,TB,root-12+x,127,1.0);n(4,TB,root-12+x,124,.9);n(5,TB,root+x,120,.7);n(6,TB,root+12+x,118,1.1)
n(9,TB,49,127,1.5);n(9,TB,57,127,1.5);n(9,TB,36,127,.2);n(10,TB,35,127,1)
mid=mido.MidiFile(ticks_per_beat=TPQ);tr=mido.MidiTrack();mid.tracks.append(tr);tr.append(mido.MetaMessage('set_tempo',tempo=1000000))
for c,p in PR.items():tr.append(mido.Message('program_change',channel=c,program=p,time=0))
pan={0:54,1:78,2:84,3:44,4:80,5:90,6:64,7:86,8:70,10:64,11:64}
for c,p in pan.items():tr.append(mido.Message('control_change',channel=c,control=10,value=p,time=0));tr.append(mido.Message('control_change',channel=c,control=91,value=46,time=0))
M=[]
for t,c,p,v,d in ev:
    if 0<=p<128 and v>0:M.append((int(t*TPQ),1,mido.Message('note_on',channel=c,note=p,velocity=v)));M.append((int((t+d)*TPQ),0,mido.Message('note_off',channel=c,note=p,velocity=0)))
M.sort(key=lambda x:(x[0],x[1]));last=0
for t,_o,m in M:m.time=t-last;last=t;tr.append(m)
mid.save('score.mid');subprocess.run('fluidsynth -ni -g 0.55 -r 44100 -F score.wav /usr/share/sounds/sf2/FluidR3_GM.sf2 score.mid',shell=True,capture_output=True)
