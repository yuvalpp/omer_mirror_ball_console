import sys,math,pickle,os,hashlib
from paths import *
import cadquery as cq
from hlr import load
from OCP.HLRBRep import HLRBRep_Algo,HLRBRep_HLRToShape
from OCP.HLRAlgo import HLRAlgo_Projector
from OCP.gp import gp_Ax2,gp_Pnt,gp_Dir
from OCP.BRepLib import BRepLib
from OCP.TopExp import TopExp_Explorer
from OCP.TopAbs import TopAbs_EDGE
from OCP.TopoDS import TopoDS
from OCP.BRepAdaptor import BRepAdaptor_Curve
from OCP.GCPnts import GCPnts_QuasiUniformDeflection
import numpy as np
V=lambda *a: np.array(a,float)
def view(name):
    return {"front":(V(0,-1,0),V(0,0,1)),"right":(V(1,0,0),V(0,0,1)),"top":(V(0,0,1),V(0,1,0)),"bottom":(V(0,0,-1),V(0,1,0)),
     "iso":(V(1,-1.35,.8),None),"isob":(V(1,-1.35,-.8),None)}[name]
def frame(vw):
    d,u=view(vw) if isinstance(vw,str) else vw; d=d/np.linalg.norm(d)
    if u is None: u=V(0,0,1)-d*d[2]
    u=u-d*(u@d); u/=np.linalg.norm(u); r=np.cross(u,d); return d,u,r
def edges(shape,defl):
    out=[]
    if shape is None or shape.IsNull(): return out
    BRepLib.BuildCurves3d_s(shape); e=TopExp_Explorer(shape,TopAbs_EDGE)
    while e.More():
        c=BRepAdaptor_Curve(TopoDS.Edge_s(e.Current()))
        try:
            q=GCPnts_QuasiUniformDeflection(c,defl); out.append([(q.Value(i).X(),q.Value(i).Y()) for i in range(1,q.NbPoints()+1)])
        except Exception: pass
        e.Next()
    return out
def hlr(shapes,vw,hidden=False,defl=.05,key=None):
    f=BUILD+"cache_"+hashlib.md5(repr((key,vw if isinstance(vw,str) else [list(x) if x is not None else None for x in vw],hidden,defl)).encode()).hexdigest()+".pkl"
    if key and os.path.exists(f): return pickle.load(open(f,"rb"))
    d,u,r=frame(vw); a=HLRBRep_Algo()
    for s in shapes: a.Add(s.wrapped)
    a.Projector(HLRAlgo_Projector(gp_Ax2(gp_Pnt(0,0,0),gp_Dir(*d),gp_Dir(*r)))); a.Update(); a.Hide(); h=HLRBRep_HLRToShape(a)
    res={"v":edges(h.VCompound(),defl)+edges(h.OutLineVCompound(),defl),"h":(edges(h.HCompound(),defl)+edges(h.OutLineHCompound(),defl)) if hidden else []}
    if key: pickle.dump(res,open(f,"wb"))
    return res
def cut(s,y=0,side=+1):
    "keep y>=y0 (looking from the front)"
    b=cq.Workplane("XY").box(1000,1000,1000).translate((0,y+side*500,0)).val(); return s.intersect(b)
def secfaces(s,y=0,defl=.05):
    "polygons (x,z) of the cut at y"
    pl=cq.Face.makePlane(1000,1000,(0,y,0),(0,-1,0)); r=s.intersect(pl); out=[]
    for f in r.Faces():
        loops=[]
        for w in [f.outerWire()]+f.innerWires():
            P=[]
            for e in cq.Wire.assembleEdges(w.Edges()).Edges() if False else w.Edges():
                n=2 if e.geomType()=="LINE" else 40
                P.append([(p.x,p.z) for p in e.positions([i/(n-1) for i in range(n)])])
            # chain
            L=P.pop(0)
            while P:
                for i,q in enumerate(P):
                    if math.dist(q[0],L[-1])<1e-3: L+=q[1:];P.pop(i);break
                    if math.dist(q[-1],L[-1])<1e-3: L+=q[::-1][1:];P.pop(i);break
                else: break
            loops.append(L)
        out.append(loops)
    return out
