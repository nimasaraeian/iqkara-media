#!/usr/bin/env python3
"""Music-only soundtrack for reel2 (no voice). Usage: music.py <workdir>  (spec.json: durs, mood, sfx)
96 BPM; calm = soft pads+pluck, tense = drone+heartbeat+riser, bright = full beat (kick/clap/hat/bass/arp).
Writes <workdir>/audio.m4a"""
import json,sys,subprocess,wave,numpy as np
W=sys.argv[1]; S=json.load(open(f'{W}/spec.json')); SR=44100; rng=np.random.default_rng(7)
durs=S['durs']; T=sum(durs); n=int((T+3)*SR); L=np.zeros(n); R=np.zeros(n)
starts=np.cumsum([0]+durs[:-1]); mood=S['mood']; BEAT=60/96
def add(x,at,g=1.,pan=0.):
    i=int(at*SR)
    if i>=n or i<0: return
    j=min(n,i+len(x)); x=x[:j-i]*g; L[i:j]+=x*(1-pan); R[i:j]+=x*(1+pan)
def lp(x,a):  # one-pole lowpass, a in (0,1] (scalar or per-sample array)
    if np.ndim(a)==0:
        try:
            from scipy.signal import lfilter; return lfilter([a],[1,a-1],x)
        except ImportError: a=np.full(len(x),a)
    y=np.empty_like(x); s=0.
    for i in range(len(x)): s+=a[i]*(x[i]-s); y[i]=s
    return y
def saw(f,d,det=0.):
    t=np.arange(int(d*SR))/SR; return sum(2*((t*f*(1+k*det))%1)-1 for k in (-1,0,1))/3
def env(d,a,r):
    t=np.arange(int(d*SR))/SR; return np.clip(np.minimum(t/a,(d-t)/r),0,1)
NOTE=lambda m:440*2**((m-69)/12)
# chords as midi
PROG={'calm':[[57,60,64],[53,57,60],[48,52,55],[55,59,62]],      # Am F C G
      'tense':[[45,52,57],[46,53,58]],                             # A5 Bb5 (dark)
      'bright':[[48,52,55,60],[55,59,62,67],[57,60,64,69],[53,57,60,65]]}  # C G Am F
bar=BEAT*4; tt=0; seg=[]
for k,(st,d) in enumerate(zip(starts,durs)): seg.append((st,st+d,mood[k]))
# merge consecutive scenes with same mood into sections
sec=[]
for a,b,m in seg:
    if sec and sec[-1][2]==m: sec[-1][1]=b
    else: sec.append([a,b,m])
for a,b,m in sec:
    ch=PROG[m]; t=a; ci=0
    while t<b-0.05:
        d=min(bar,b-t+0.6); c=ch[ci%len(ch)]
        # pad
        for nn in c:
            x=lp(saw(NOTE(nn),d+.8,.004),.035 if m!='bright' else .06)*env(d+.8,.4,.7)
            add(x,t,.05 if m=='calm' else .045,pan=.3*((nn%3)-1))
        # bass
        if m!='tense':
            for q in range(4 if m=='bright' else 2):
                bt=t+q*(BEAT if m=='bright' else 2*BEAT)
                if bt<b: bd=BEAT*.9; tb=np.arange(int(bd*SR))/SR; add(np.sin(2*np.pi*NOTE(c[0]-12)*tb)*np.exp(-tb*3),bt,.28)
        else:
            x=np.sin(2*np.pi*NOTE(c[0]-12)*np.arange(int((d+.5)*SR))/SR)*env(d+.5,.3,.5); add(x,t,.22)
        # pluck / arp
        if m in('calm','bright'):
            step=BEAT/2 if m=='bright' else BEAT
            for q in range(int(bar/step)):
                pt=t+q*step
                if pt>=b-.1: break
                nn=c[[0,1,2,1,3%len(c),2,1,2][q%8]]+12; pd=.5; tp=np.arange(int(pd*SR))/SR
                x=(np.sin(2*np.pi*NOTE(nn)*tp)+.3*np.sin(4*np.pi*NOTE(nn)*tp))*np.exp(-tp*7)
                add(x,pt,.07 if m=='bright' else .055,pan=.35*np.sin(q))
        # drums (bright)
        if m=='bright':
            for q in range(8):
                ht=t+q*BEAT/2
                if ht>=b: break
                hd=.06; h=np.diff(rng.standard_normal(int(hd*SR)+1))*np.exp(-np.arange(int(hd*SR))/SR*80); add(h,ht,.05,pan=.4)
            for q in range(4):
                kt=t+q*BEAT
                if kt>=b: break
                kd=.35; tk=np.arange(int(kd*SR))/SR; f=50+90*np.exp(-tk*30); add(np.sin(2*np.pi*np.cumsum(f)/SR)*np.exp(-tk*9),kt,.55)
                if q%2==1: cd=.18; cl=rng.standard_normal(int(cd*SR))*np.exp(-np.arange(int(cd*SR))/SR*25); add(lp(cl,.5),kt,.12)
        # heartbeat + riser (tense)
        if m=='tense':
            for q in range(4):
                ht=t+q*BEAT
                if ht>=b: break
                for off,g in ((0,.5),(.2,.32)):
                    tk=np.arange(int(.25*SR))/SR; add(np.sin(2*np.pi*(48+20*np.exp(-tk*25))*tk)*np.exp(-tk*14),ht+off,g)
        t+=bar; ci+=1
    if m=='tense':  # riser into the end of the section
        rd=min(3.,b-a); tr=np.arange(int(rd*SR))/SR; x=lp(rng.standard_normal(len(tr)),.05+.3*tr/rd)*(tr/rd)**2
        add(x,b-rd,.35)
for sc,t,kind in S.get('sfx',[]):
    at=starts[sc]+t
    if kind=='tick': tk=np.arange(int(.05*SR))/SR; add(np.sin(2*np.pi*2400*tk)*np.exp(-tk*120),at,.18)
    elif kind=='boom':
        tk=np.arange(int(2.5*SR))/SR; f=58*np.exp(-tk*1.3)+30; add(np.sin(2*np.pi*np.cumsum(f)/SR)*np.exp(-tk*1.8),at,.9)
        add(lp(rng.standard_normal(int(.8*SR)),.2)*np.exp(-np.arange(int(.8*SR))/SR*6),at,.4)
    elif kind=='ding':
        for f,g in ((1318.5,.14),(1975.5,.06)):
            tk=np.arange(int(1.2*SR))/SR; add(np.sin(2*np.pi*f*tk)*np.exp(-tk*4),at,g)
    elif kind=='pop':
        tk=np.arange(int(.2*SR))/SR; add(np.sin(2*np.pi*(700+500*np.exp(-tk*40))*tk)*np.exp(-tk*18),at,.12)
    elif kind=='whoosh':
        d=.8; x=lp(rng.standard_normal(int(d*SR)),.12)*np.sin(np.pi*np.arange(int(d*SR))/(d*SR)); add(x,at-.4,.22)
# simple reverb (noise IR)
ir_t=np.arange(int(1.6*SR))/SR; ir=rng.standard_normal(len(ir_t))*np.exp(-ir_t*3.2); ir/=np.abs(ir).sum()/6
def rev(x):
    N=1<<int(np.ceil(np.log2(len(x)+len(ir)))); y=np.fft.irfft(np.fft.rfft(x,N)*np.fft.rfft(ir,N),N)[:len(x)]; return x+.35*y
L=rev(L); R=rev(R); m=np.stack([L,R],1); m=m/np.abs(m).max()*.8
with wave.open(f'{W}/music.wav','wb') as w:
    w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes((m*32767).astype('<i2').tobytes())
subprocess.run(['ffmpeg','-y','-loglevel','error','-i',f'{W}/music.wav','-af',f'atrim=0:{T:.2f},afade=t=in:d=0.3,afade=t=out:st={T-1.5:.2f}:d=1.5,loudnorm=I=-14:TP=-1.5','-ar','44100','-c:a','aac','-b:a','192k',f'{W}/audio.m4a'],check=True)
print('music ok',round(T,2))
