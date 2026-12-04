#!/usr/bin/env python3
"""Musik latar orisinal bebas lisensi (petikan ala kacapi, laras pentatonis + pad lembut).
Pemakaian: python3 scripts/musik.py <keluaran.wav> <detik> [suasana: tenang|semangat|haru] [seed]"""
import sys, numpy as np, wave
SR=44100
def pluck(f,dur,decay=0.996):
    n=int(SR*dur); N=max(2,int(SR/f)); buf=np.random.uniform(-1,1,N); out=np.zeros(n)
    for i in range(n):
        out[i]=buf[i%N]; buf[i%N]=decay*0.5*(buf[i%N]+buf[(i+1)%N])
    return out*np.exp(-np.linspace(0,3,n))
def pad(freqs,dur):
    t=np.arange(int(SR*dur))/SR; s=sum(np.sin(2*np.pi*f*t)*0.5+np.sin(2*np.pi*f*1.003*t)*0.5 for f in freqs)
    env=np.minimum(1,t/2)*np.minimum(1,(dur-t)/2); return s*env/len(freqs)
def main(out,secs,mood='tenang',seed=1):
    rng=np.random.default_rng(seed); np.random.seed(seed)
    base={'tenang':196.0,'semangat':220.0,'haru':174.6}[mood]
    scale=[1,9/8,5/4,3/2,5/3,2,9/4,5/2]   # pentatonis
    bpm={'tenang':72,'semangat':100,'haru':64}[mood]; beat=60/bpm
    total=int(SR*secs)+SR*2; mix=np.zeros(total)
    chords=[[1,3/2,2],[5/3*0.5,5/4,5/3],[3/4,9/8,3/2],[1,5/4,3/2]]
    t=0.0; k=0
    while t<secs:
        ch=chords[k%4]; seg=pad([base*0.5*c for c in ch],beat*8); i=int(t*SR); mix[i:i+len(seg)]+=0.18*seg[:total-i]
        for b in range(8):
            if rng.random()< (0.85 if mood=='semangat' else 0.6):
                f=base*rng.choice(scale)*(2 if rng.random()<0.3 else 1); p=pluck(f,beat*3)
                j=int((t+b*beat+(beat/2 if rng.random()<0.25 else 0))*SR); mix[j:j+len(p)]+=0.22*p[:max(0,total-j)]
        t+=beat*8; k+=1
    mix=mix[:int(SR*secs)]
    # reverb sederhana
    for d,g in [(0.031,0.35),(0.057,0.25),(0.089,0.18)]:
        s=int(SR*d); mix[s:]+=g*mix[:-s]
    mix/=np.max(np.abs(mix))+1e-9; mix*=0.8
    fade=int(SR*2); mix[:fade]*=np.linspace(0,1,fade); mix[-fade:]*=np.linspace(1,0,fade)
    st=np.stack([mix,np.roll(mix,int(SR*0.012))],1)
    with wave.open(out,'wb') as w:
        w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes((st*32767).astype('<i2').tobytes())
if __name__=='__main__':
    a=sys.argv; main(a[1],float(a[2]),a[3] if len(a)>3 else 'tenang',int(a[4]) if len(a)>4 else 1)
