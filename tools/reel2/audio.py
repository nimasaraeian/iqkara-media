#!/usr/bin/env python3
"""Synth music bed + sfx for reel2, then mix voice. Usage: audio.py <workdir>  (needs spec.json, v1..vN.mp3)
mood per scene in spec['mood'] (calm|tense|bright), sfx in spec['sfx']=[[scene,t,kind],..] kinds: tick boom ding pop whoosh"""
import json,sys,subprocess,numpy as np,wave,os
W=sys.argv[1]; S=json.load(open(f'{W}/spec.json')); SR=44100
durs=S['durs']; T=sum(durs); n=int(T*SR)+SR; L=np.zeros(n); Rr=np.zeros(n)
starts=np.cumsum([0]+durs[:-1])
def add(sig,at,pan=0.0,g=1.0):
    i=int(at*SR); j=min(n,i+len(sig)); sig=sig[:j-i]*g
    L[i:j]+=sig*(1-pan)/1.0; Rr[i:j]+=sig*(1+pan)/1.0
def tone(f,d,a=.01,r=1.0,wave='sine'):
    t=np.arange(int(d*SR))/SR; s=np.sin(2*np.pi*f*t)+.3*np.sin(4*np.pi*f*t+.5)+.12*np.sin(6*np.pi*f*t)
    env=np.minimum(1,t/a)*np.minimum(1,(d-t)/r); return s*np.clip(env,0,1)
CH={'calm':[110,164.81,220,261.63],'tense':[98,146.83,207.65,233.08],'bright':[130.81,196,261.63,329.63,392]}
mood=S.get('mood',['calm']*len(durs))
for k,(st,d) in enumerate(zip(starts,durs)):
    for idx,f in enumerate(CH[mood[k]]):
        t=np.arange(int((d+1.2)*SR))/SR
        s=(np.sin(2*np.pi*f*t)+.5*np.sin(2*np.pi*f*1.003*t)+.25*np.sin(2*np.pi*f*2.001*t))*(1+.25*np.sin(2*np.pi*.25*t+idx))
        env=np.minimum(1,t/0.8)*np.minimum(1,(d+1.2-t)/1.0); add(s*np.clip(env,0,1)*.035,st,pan=(idx%2*2-1)*.4)
    if mood[k]=='tense':  # heartbeat pulse
        for b in np.arange(0,d,0.75):
            t=np.arange(int(.25*SR))/SR; add(np.sin(2*np.pi*55*t)*np.exp(-t*18)*.5,st+b); add(np.sin(2*np.pi*50*t)*np.exp(-t*20)*.35,st+b+.22)
    if mood[k]=='bright':  # soft arpeggio
        notes=CH['bright'][2:]+[523.25]
        for m,b in enumerate(np.arange(.2,d-.3,0.375)):
            add(tone(notes[m%len(notes)],.6,a=.005,r=.55)*.05,st+b,pan=.3*np.sin(m))
def noise(d): return np.random.randn(int(d*SR))
for sc,t,kind in S.get('sfx',[]):
    at=starts[sc]+t
    if kind=='tick': tt=np.arange(int(.05*SR))/SR; add(np.sin(2*np.pi*2400*tt)*np.exp(-tt*120)*.25,at)
    elif kind=='boom':
        tt=np.arange(int(2.2*SR))/SR; f=60*np.exp(-tt*1.2)+32; ph=2*np.pi*np.cumsum(f)/SR
        add(np.sin(ph)*np.exp(-tt*2.2)*.9,at); nz=noise(.6)*np.exp(-np.arange(int(.6*SR))/SR*9)*.25; add(nz,at)
    elif kind=='ding':
        for f,g in [(1318.5,.18),(1975.5,.08)]: add(tone(f,1.2,a=.003,r=1.1)*g,at)
    elif kind=='pop': add(tone(880,.25,a=.003,r=.22)*.15,at); add(tone(1320,.2,a=.003,r=.18)*.08,at+.06)
    elif kind=='whoosh':
        d=.9; x=noise(d); out=np.zeros_like(x); y=0
        cut=np.linspace(.02,.35,len(x)); cut=np.concatenate([cut[:len(x)//2],cut[:len(x)//2][::-1],[cut[0]]*(len(x)%2)])
        for i in range(len(x)): y+=cut[i]*(x[i]-y); out[i]=y
        env=np.sin(np.pi*np.arange(len(x))/len(x)); add(out*env*.5,at-.45,pan=0)
m=np.stack([L,Rr],1); m=m/max(1e-9,np.abs(m).max())*.55
with wave.open(f'{W}/bed.wav','wb') as w:
    w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes((m*32767).astype('<i2').tobytes())
# voice: each line starts .35s into its scene; duck music under voice
ins=['-i',f'{W}/bed.wav']; fl=[]
for k in range(len(durs)):
    ins+=['-i',f'{W}/v{k+1}.mp3']; ms=int((starts[k]+.35)*1000); fl.append(f'[{k+1}:a]adelay={ms}|{ms},volume=1.6[v{k}]')
vo=''.join(f'[v{k}]' for k in range(len(durs)))
fl.append(f'{vo}amix=inputs={len(durs)}:normalize=0[vo]')
fl.append('[vo]asplit[vo1][vo2]')
fl.append('[0:a][vo1]sidechaincompress=threshold=0.05:ratio=6:attack=20:release=400[bd]')
fl.append(f'[bd][vo2]amix=inputs=2:normalize=0,atrim=0:{T:.2f},afade=t=out:st={T-1.2:.2f}:d=1.2,loudnorm=I=-14:TP=-1.5[out]')
subprocess.run(['ffmpeg','-y','-loglevel','error',*ins,'-filter_complex',';'.join(fl),'-map','[out]','-ar','44100','-c:a','aac','-b:a','192k',f'{W}/audio.m4a'],check=True)
print('audio ok',round(T,2))
