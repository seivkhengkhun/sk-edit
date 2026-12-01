import json, numpy as np
from scipy.io import wavfile
def energy(p):
    sr,x=wavfile.read(p); x=x.astype(np.float32)/32768; w=int(sr*0.01)
    n=len(x)//w; return 20*np.log10(np.sqrt((x[:n*w].reshape(n,w)**2).mean(1))+1e-9)
E={'A':energy('c1220/a.wav'),'B':energy('c1218/a.wav')}
segs=json.load(open('segs.json')); out=[]
for s,a,b in segs:
    e=E[s]; i0,i1=int(a*100),int(b*100); cur=a; run=0; quiet=e[i0:i1]<-40
    k=0; pieces=[]
    while k<len(quiet):
        if quiet[k]:
            j=k
            while j<len(quiet) and quiet[j]: j+=1
            L=(j-k)/100
            if L>0.15 and k>0 and j<len(quiet):
                ta=a+k/100+0.05; tb=a+j/100-0.05      # keep 50 ms each side
                pieces.append((cur,ta)); cur=tb
            k=j
        else: k+=1
    pieces.append((cur,b))
    out+= [(s,round(p,3),round(q,3)) for p,q in pieces if q-p>0.08]
json.dump(out,open('segs2.json','w'))
print(len(segs),'->',len(out),'segs; dur',round(sum(q-p for _,p,q in out),2))
