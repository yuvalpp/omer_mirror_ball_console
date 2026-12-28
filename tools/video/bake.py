import os; os.chdir(os.path.dirname(os.path.abspath(__file__)))
import json,numpy as np,trimesh
from embreex import rtcore_scene as rs
from embreex.mesh_construction import TriangleMesh
meta=json.load(open("model.json")); blob=open("model.bin","rb").read()
g=lambda a,t:np.frombuffer(blob,t,a[1],a[0])
def grp(p,i):
    if p in("Rotor","Rotor cap","Pulley frame","Pulley","Cord spool"): return "turn"
    if p=="Drum": return "drum"
    if p in("Hanger","Cross pin","Mirror ball"): return "travel"
    if p=="Motor gear": return "gear"
    if p=="Screw M3": return "turn" if i<3 or 4<=i<16 else("travel" if i==3 else "fixed")
    return "fixed"
def sub(P,N,I,m=4.0):
    P=P.astype('f8');N=N.astype('f8')
    for _ in range(7):
        A=P[I]; e=np.stack([np.linalg.norm(A[:,1]-A[:,0],axis=1),np.linalg.norm(A[:,2]-A[:,1],axis=1),np.linalg.norm(A[:,0]-A[:,2],axis=1)],1); L=e>m
        if not L.any(): break
        E=np.concatenate([np.sort(I[:,[0,1]],1),np.sort(I[:,[1,2]],1),np.sort(I[:,[2,0]],1)]); fl=np.concatenate([L[:,0],L[:,1],L[:,2]])
        u,inv=np.unique(E[:,0].astype('i8')*len(P)+E[:,1],return_inverse=True); nd=np.zeros(len(u),bool); nd[inv[fl]]=True
        idx=-np.ones(len(u),'i8'); idx[nd]=len(P)+np.arange(nd.sum()); a=u[nd]//len(P);b=u[nd]%len(P)
        P2=np.vstack([P,(P[a]+P[b])/2]); n=N[a]+N[b]; n/=np.linalg.norm(n,axis=1)[:,None]+1e-9; N2=np.vstack([N,n])
        F=len(I); m0,m1,m2=idx[inv[:F]],idx[inv[F:2*F]],idx[inv[2*F:]]; T=[]
        k=(m0>=0)*1+(m1>=0)*2+(m2>=0)*4; v=I
        T.append(v[k==0])
        def add(s,*t):
            if s.any():
                for a_ in t: T.append(np.stack([c[s] for c in a_],1))
        v0,v1,v2=v[:,0],v[:,1],v[:,2]
        add(k==1,(v0,m0,v2),(m0,v1,v2)); add(k==2,(v1,m1,v0),(m1,v2,v0)); add(k==4,(v2,m2,v1),(m2,v0,v1))
        add(k==3,(m0,v1,m1),(v0,m0,m1),(v0,m1,v2)); add(k==6,(m1,v2,m2),(v1,m1,m2),(v1,m2,v0)); add(k==5,(m2,v0,m0),(v2,m2,m0),(v2,m0,v1)); add(k==7,(v0,m0,m2),(m0,v1,m1),(m2,m1,v2),(m0,m1,m2))
        P,N,I=P2,N2,np.vstack(T).astype('i8')
    return P,N,I
M=[]
for m in meta: M.append((m["p"],m["i"],grp(m["p"],m["i"]),g(m["pos"],'<f4').reshape(-1,3),g(m["nor"],'<f4').reshape(-1,3),g(m["idx"],'<u4').reshape(-1,3)))
disc=trimesh.creation.cylinder(radius=400,height=1,sections=64); disc.apply_translation((0,0,.55))
def scene(sel,ceil=True):
    T=[P[I] for p,i,gg,P,N,I in M if sel(p,i,gg)]
    if ceil: T.append(disc.triangles)
    s=rs.EmbreeScene(); TriangleMesh(s,np.concatenate(T).astype('f4')); return s
ns=("Shell","Mirror ball")
S={"turn":scene(lambda p,i,q:q in("turn","drum") and p not in ns),"drum":scene(lambda p,i,q:q in("turn","drum")),"travel":scene(lambda p,i,q:q=="travel",False),"gear":scene(lambda p,i,q:p not in ns and q!="travel"),"fixed":scene(lambda p,i,q:p not in ns and q!="travel"),"Shell":scene(lambda p,i,q:p=="Shell"),"nb":scene(lambda p,i,q:p in("Gear motor N20 with encoder","Motor gear"),False),"eye":scene(lambda p,i,q:p=="Mirror ball",False)}
rng=np.random.default_rng(3); K=96
u=(np.arange(K)+.5)/K; ph=np.pi*(1+5**.5)*np.arange(K); D=np.stack([np.sqrt(u)*np.cos(ph),np.sqrt(u)*np.sin(ph),np.sqrt(1-u)],1)
def ao(P,N,s,R=32.):
    t=np.where(np.abs(N[:,:1])>.8,np.array([[0,1.,0]]),np.array([[1.,0,0]])); a=np.cross(t,N); a/=np.linalg.norm(a,axis=1)[:,None]; b=np.cross(N,a); o=(P+N*.12).astype('f4'); occ=np.zeros(len(P))
    for d in D:
        w=(a*d[0]+b*d[1]+N*d[2]).astype('f4'); r=s.run(o,w,query='DISTANCE',dists=np.full(len(P),R,'f4')); occ+=np.where(r<R,(1-r/R)**.7,0)
    return 1-occ/K
out=bytearray(); mt=[]; n=0
def put(a,t):
    o=len(out); out.extend(a.astype(t).tobytes()); 
    while len(out)%4: out.append(0)
    return [o,int(a.size)]
for m,(p,i,gg,P,N,I) in zip(meta,M):
    s=S["Shell"] if p=="Shell" else S["nb"] if p in("Gear motor N20 with encoder","Motor gear") else S["eye"] if p=="Mirror ball" else S[gg]
    def one(P,N,I,plain=False):
        P,N,I=sub(P,N,I.astype('i8'),12. if p=="Shell" else 4.); A=ao(P,N,s); return dict(pos=put(P,'<f4'),nor=put(N,'<f4'),idx=put(I,'<u4'),ao=put(np.clip(A*255,0,255),'u1')),len(I)
    small=p in("Screw M3","Ceiling screw","Washer M4")
    r,k=one(P,N,I) if not small else (dict(pos=put(P,'<f4'),nor=put(N,'<f4'),idx=put(I,'<u4')),len(I)); n+=k
    r.update(p=p,i=i)
    if "cut" in m: c=m["cut"]; r["cut"],k=one(g(c["pos"],'<f4').reshape(-1,3),g(c["nor"],'<f4').reshape(-1,3),g(c["idx"],'<u4').reshape(-1,3))
    mt.append(r); print(p,i,k)
open("web/model.bin","wb").write(out); json.dump(mt,open("web/model.json","w")); print(n,"tris",len(out)/1e6,"MB")
