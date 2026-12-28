import sys,json,math,os; HERE=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,HERE+"/../drawings"); os.chdir(HERE)
import numpy as np
from dwglib import load
from collections import Counter
cnt=Counter(); blob=bytearray(); meta=[]
def put(a,t):
    global blob
    o=len(blob); blob+=a.astype(t).tobytes()
    while len(blob)%4: blob+=b'\0'
    return [o,int(a.size)]
def mesh(s,tol=.06,ang=.18):
    P=[];N=[];I=[];b=0
    for f in s.Faces():
        try: v,t=f.tessellate(tol,ang)
        except Exception as e: print("skip",e); continue
        if not t: continue
        v=np.array([(q.x,q.y,q.z) for q in v]); t=np.array(t)
        n=np.zeros_like(v); fn=np.cross(v[t[:,1]]-v[t[:,0]],v[t[:,2]]-v[t[:,0]])
        for k in range(3): np.add.at(n,t[:,k],fn)
        n/=np.linalg.norm(n,axis=1)[:,None]+1e-12
        P.append(v);N.append(n);I.append(t+b);b+=len(v)
    return np.vstack(P),np.vstack(N),np.vstack(I)
import cadquery as cq
half=cq.Workplane("XY").box(1000,1000,1000).translate((0,500,0)).val()
for n,p,s in load(HERE+"/../../hardware/cad/step/orbit-3.1-docked.step"):
    i=cnt[p]; cnt[p]+=1
    if p=="Mirror ball":
        # keep the metal cap and eye only
        b=cq.Workplane("XY").box(30,30,40).translate((0,0,-51+20)).val(); s=s.intersect(b)
    P,N,I=mesh(s)
    m=dict(p=p,i=i,pos=put(P,'<f4'),nor=put(N,'<f4'),idx=put(I,'<u4')); 
    if p in("Base","Shell","Rotor","Rotor cap","Drum","Pulley frame","Hanger","Cord spool","Cord sleeve"):
        c=s.intersect(half); P,N,I=mesh(c); m["cut"]=dict(pos=put(P,'<f4'),nor=put(N,'<f4'),idx=put(I,'<u4'))
    meta.append(m); print(p,i,len(I))
open("model.bin","wb").write(blob); json.dump(meta,open("model.json","w")); print(len(blob)/1e6,"MB")
