#!/usr/bin/env python3
"""Energetic, phone-audible soundtrack for reel2 (no voice). Usage: music.py <workdir>
spec.json: durs, mood per scene (calm|tense|bright), sfx [[scene,t,kind]].  124 BPM.
Most energy sits in 150 Hz-5 kHz so phone speakers play it: click kick, saw bass with harmonics,
16th pluck arp, sidechained supersaw chords, hats, claps, snare-roll riser before the drop.
Writes <workdir>/music.wav and audio.m4a"""
import json,sys,subprocess,wave,numpy as np
from scipy.signal import lfilter,butter,sosfilt
W=sys.argv[1]; S=json.load(open(f'{W}/spec.json')); SR=44100; rng=np.random.default_rng(3)
durs=S['durs']; T=sum(durs); n=int((T+3)*SR); L=np.zeros(n); R=np.zeros(n); SC=np.zeros(n)  # SC = sidechain env
starts=np.cumsum([0]+durs[:-1]); mood=S['mood']; BPM=124; B=60/BPM; S16=B/4
def add(x,at,g=1.,pan=0.):
    i=int(round(at*SR))
    if i>=n or i+len(x)<=0: return
    if i<0: x=x[-i:]; i=0
    j=min(n,i+len(x)); x=x[:j-i]*g; L[i:j]+=x*(1-pan); R[i:j]+=x*(1+pan)
def filt(x,f,kind='low',o=2): return sosfilt(butter(o,f,kind,fs=SR,output='sos'),x)
def saw(f,d,det=0.,v=3):
    t=np.arange(int(d*SR))/SR; ks=np.linspace(-1,1,v) if v>1 else [0]
    return sum(2*((t*f*(1+k*det)+k*.37)%1)-1 for k in ks)/len(ks)
def sq(f,d): t=np.arange(int(d*SR))/SR; return np.sign(np.sin(2*np.pi*f*t))
NOTE=lambda m:440*2**((m-69)/12)
def ex(d,k): return np.exp(-np.arange(int(d*SR))/SR*k)
# --- instruments
def kick(at,g=1.):
    d=.32; t=np.arange(int(d*SR))/SR; f=45+160*np.exp(-t*35)
    body=np.sin(2*np.pi*np.cumsum(f)/SR)*np.exp(-t*10)
    click=filt(rng.standard_normal(int(.012*SR)),2500,'high')*ex(.012,300)
    x=np.tanh(2.2*body)*.55; x[:len(click)]+=click*1.0; add(x,at,.7*g)
    i=int(at*SR); k=np.exp(-np.arange(int(.28*SR))/SR*9); j=min(n,i+len(k)); SC[i:j]=np.maximum(SC[i:j],k[:j-i])
def clap(at,g=1.):
    x=np.zeros(int(.25*SR))
    for o in (0,.011,.022): b=filt(rng.standard_normal(int(.2*SR)),[900,5000],'band')*ex(.2,22); i=int(o*SR); x[i:i+len(b)]+=b[:len(x)-i]
    add(x,at,.5*g)
def hat(at,g=1.,open_=False):
    d=.25 if open_ else .05; x=filt(rng.standard_normal(int(d*SR)),7000,'high')*ex(d,10 if open_ else 90); add(x,at,.3*g,pan=.25)
def snare(at,g=1.):
    d=.18; t=np.arange(int(d*SR))/SR; x=filt(rng.standard_normal(len(t)),[1500,7000],'band')*np.exp(-t*20)+.5*np.sin(2*np.pi*200*t)*np.exp(-t*30); add(x,at,.3*g)
def bass(m,at,d,g=1.):  # saw bass, harmonics kept up to ~1.2k so phones hear it
    x=filt(saw(NOTE(m),d,.006,2),1200)*np.minimum(1,ex(d,4)*1.3); x=np.tanh(1.8*x); add(x,at,.2*g)
def pluck(m,at,g=1.,pan=0.):
    d=.32; x=filt(saw(NOTE(m),d,.003,2)*.7+sq(NOTE(m),d)*.3,4500)*ex(d,11); add(x,at,.24*g,pan)
def stab(chord,at,d,g=1.,cut=3000):
    x=sum(filt(saw(NOTE(m),d,.012,3),cut) for m in chord)/len(chord)*np.minimum(1,np.arange(int(d*SR))/SR/.01)*ex(d,1.2)
    add(x,at,.34*g,pan=-.15); add(x,at+.012,.34*g,pan=.15)
# chords (midi): minor for calm/tense, major-ish lift for bright
P={'calm':[[57,60,64,69],[53,57,60,65],[48,52,55,60],[55,59,62,67]],
   'tense':[[57,60,64],[58,62,65],[57,60,64],[56,60,63]],
   'bright':[[60,64,67,72],[55,59,62,67],[57,60,64,69],[53,57,60,65]]}
sec=[]
for k,(st,d) in enumerate(zip(starts,durs)):
    if sec and sec[-1][2]==mood[k]: sec[-1][1]=st+d
    else: sec.append([st,st+d,mood[k]])
for si,(a,b,m) in enumerate(sec):
    t0=a; steps=int((b-a)/S16)
    for s in range(steps):
        t=t0+s*S16; bar=s//16; beat=(s%16)//4; sub=s%4; ch=P[m][bar%4]; root=ch[0]-24
        lead_in=(b-t)<B*2 and si<len(sec)-1   # last 2 beats before next section: snare roll
        if m=='calm':
            if sub==0: kick(t,.55 if bar==0 else .8)
            if sub==2: hat(t,1.,open_=True)
            if s%16==0: stab(ch,t,B*4,.55,cut=1800+bar*500)
            arp=[0,2,1,3,2,1,3,2]; pluck(ch[arp[s%8]%len(ch)]+12,t,.8 if s%2==0 else .5,pan=.3*np.sin(s))
            if sub==2: bass(root+12,t,S16*1.8,.6)
        elif m=='tense':
            if sub==0: kick(t,1.)
            if sub in(1,3): hat(t,.7)
            if beat in(1,3) and sub==0: clap(t,.8)
            bass(root+12 if sub!=0 else root+12,t,S16*.9,.9 if sub==2 else .6)   # driving 16th bass
            if s%8==0: stab(ch,t,B*2,.5,cut=2200)
            if s%2==0: pluck(ch[(s//2)%len(ch)]+24,t,.45,pan=-.3)
        else:  # bright drop
            if sub==0: kick(t,1.1)
            hat(t,1. if sub==2 else .45,open_=(sub==2))
            if beat in(1,3) and sub==0: clap(t,1.)
            if sub==2: bass(root+12,t,S16*1.8,1.)
            if s%4==0 or s%16==14: stab(ch,t,S16*1.6,.8,cut=4000)
            arp=[0,1,2,3,2,1,2,3]; pluck(ch[arp[s%8]%len(ch)]+24,t,.9,pan=.35*np.sin(s*.7))
        if lead_in and m!='bright': snare(t,.35+.65*(1-(b-t)/(B*2)))
    if m=='tense' and si<len(sec)-1:  # riser into the drop
        rd=min(3.,b-a); tr=np.arange(int(rd*SR))/SR; x=filt(rng.standard_normal(len(tr)),[2000,9000],'band')*(tr/rd)**2.5
        add(x,b-rd,.45)
for sc,t,kind in S.get('sfx',[]):
    at=starts[sc]+t
    if kind=='tick': add(np.sin(2*np.pi*2400*np.arange(int(.04*SR))/SR)*ex(.04,120),at,.25)
    elif kind=='boom':
        tk=np.arange(int(1.8*SR))/SR; f=70*np.exp(-tk*1.5)+38; x=np.tanh(2*np.sin(2*np.pi*np.cumsum(f)/SR)*np.exp(-tk*2.2))
        add(x,at,.7); add(filt(rng.standard_normal(int(1.2*SR)),[300,6000],'band')*ex(1.2,4),at,.35)   # mid noise so phones hear the hit
    elif kind=='ding':
        for f,g in((1318.5,.16),(1975.5,.07)): add(np.sin(2*np.pi*f*np.arange(int(1.*SR))/SR)*ex(1.,5),at,g)
    elif kind=='pop': tk=np.arange(int(.15*SR))/SR; add(np.sin(2*np.pi*(900+600*np.exp(-tk*40))*tk)*np.exp(-tk*20),at,.18)
    elif kind=='whoosh':
        d=.7; x=filt(rng.standard_normal(int(d*SR)),[800,6000],'band')*np.sin(np.pi*np.arange(int(d*SR))/(d*SR)); add(x,at-.35,.25)
# sidechain pump on everything except drums would need stems; approximate with gentle global duck
duck=1-.35*SC; L*=duck; R*=duck
# short room reverb
irt=np.arange(int(.9*SR))/SR; ir=rng.standard_normal(len(irt))*np.exp(-irt*6); ir=filt(ir,5000); ir/=np.abs(ir).sum()/4
def rev(x): N=1<<int(np.ceil(np.log2(len(x)+len(ir)))); return x+.25*np.fft.irfft(np.fft.rfft(x,N)*np.fft.rfft(ir,N),N)[:len(x)]
L=filt(rev(L),70,'high'); R=filt(rev(R),70,'high')
m=np.stack([L,R],1); m/=np.abs(m).max(); m=np.tanh(1.6*m)/np.tanh(1.6)*.9
with wave.open(f'{W}/music.wav','wb') as w:
    w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes((m*32767).astype('<i2').tobytes())
subprocess.run(['ffmpeg','-y','-loglevel','error','-i',f'{W}/music.wav','-af',f'atrim=0:{T:.2f},afade=t=out:st={T-1.5:.2f}:d=1.5,loudnorm=I=-12:TP=-1','-ar','44100','-c:a','aac','-b:a','192k',f'{W}/audio.m4a'],check=True)
print('music ok',round(T,2))
