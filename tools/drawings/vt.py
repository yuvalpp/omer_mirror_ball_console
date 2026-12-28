import vtk,numpy as np,math
from vtk.util.numpy_support import numpy_to_vtk,numpy_to_vtkIdTypeArray,vtk_to_numpy
from dwglib import frame,edges
from PIL import Image
_c={}
def tess(s,tol=.08,ang=.2,fa=28):
    k=s.hashCode() if hasattr(s,"hashCode") else id(s)
    k=(k,id(s),fa)
    if k in _c: return _c[k]
    vs,fs=s.tessellate(tol,ang); P=np.array([v.toTuple() for v in vs]); F=np.array(fs)
    pts=vtk.vtkPoints(); pts.SetData(numpy_to_vtk(P,deep=1)); ca=vtk.vtkCellArray(); ca.SetCells(len(F),numpy_to_vtkIdTypeArray(np.hstack([np.full((len(F),1),3),F]).astype(np.int64).ravel(),deep=1))
    pd=vtk.vtkPolyData(); pd.SetPoints(pts); pd.SetPolys(ca)
    cl=vtk.vtkCleanPolyData(); cl.SetInputData(pd); cl.SetTolerance(1e-6); cl.Update(); 
    n=vtk.vtkPolyDataNormals(); n.SetInputData(cl.GetOutput()); n.SetFeatureAngle(fa); n.SplittingOn(); n.ConsistencyOff(); n.Update()
    sil=cl.GetOutput()
    fe=vtk.vtkFeatureEdges(); fe.SetInputData(sil); fe.BoundaryEdgesOff(); fe.NonManifoldEdgesOff(); fe.ManifoldEdgesOff(); fe.FeatureEdgesOn(); fe.SetFeatureAngle(fa); fe.ColoringOff(); fe.Update()
    _c[k]=(n.GetOutput(),sil,fe.GetOutput()); return _c[k]
def render(items,vw,ppm,box=None,lw=2.0,flat=.0,bg=(1,1,1),lines=True,pad=4,light=1.0):
    """items: list of dict(shape,color(r,g,b),off=(x,y,z),alpha,line) ; returns PIL image and fn(point3)->px"""
    d,u,r=frame(vw); ren=vtk.vtkRenderer(); ren.SetBackground(*bg); ctr=[]
    for it in items:
        pd,sil,fe=tess(it["shape"],fa=it.get("fa",28)); off=np.array(it.get("off",(0,0,0)),float)
        b=np.array(pd.GetBounds()); c=np.array([[b[i],b[2+j],b[4+k]] for i in(0,1) for j in(0,1) for k in(0,1)])+off; ctr.append(np.c_[c@r,c@u])
        m=vtk.vtkPolyDataMapper(); m.SetInputData(pd); m.ScalarVisibilityOff(); a=vtk.vtkActor(); a.SetMapper(m); a.SetPosition(*off); p=a.GetProperty(); p.SetColor(*it["color"]); p.SetAmbient(.42+flat); p.SetDiffuse(max(0,.62-flat)); p.SetSpecular(.06); p.SetOpacity(it.get("alpha",1)); 
        m.SetResolveCoincidentTopologyToPolygonOffset(); m.SetRelativeCoincidentTopologyPolygonOffsetParameters(2,2); ren.AddActor(a)
        if lines and it.get("line",True):
            si=vtk.vtkPolyDataSilhouette(); si.SetInputData(sil); si.SetDirectionToSpecifiedVector(); si.SetVector(*(-d)); si.SetEnableFeatureAngle(0); si.Update()
            for q in(si.GetOutput(),fe):
                mm=vtk.vtkPolyDataMapper(); mm.SetInputData(q); mm.ScalarVisibilityOff(); aa=vtk.vtkActor(); aa.SetMapper(mm); aa.SetPosition(*(off+d*.06)); pp=aa.GetProperty(); pp.SetColor(*it.get("lcol",(.08,.1,.12))); pp.SetLineWidth(lw); pp.SetLighting(False); pp.SetOpacity(it.get("alpha",1)); ren.AddActor(aa)
    for pts,col,w in extra_lines:
        pl=vtk.vtkPolyData(); vp=vtk.vtkPoints(); [vp.InsertNextPoint(*q) for q in pts]; ca=vtk.vtkCellArray(); ca.InsertNextCell(len(pts)); [ca.InsertCellPoint(i) for i in range(len(pts))]; pl.SetPoints(vp); pl.SetLines(ca)
        mm=vtk.vtkPolyDataMapper(); mm.SetInputData(pl); aa=vtk.vtkActor(); aa.SetMapper(mm); aa.GetProperty().SetColor(*col); aa.GetProperty().SetLineWidth(w); aa.GetProperty().SetLighting(False); ren.AddActor(aa)
    C=np.vstack(ctr); x0,y0=C.min(0)-pad; x1,y1=C.max(0)+pad
    if box: x0,y0,x1,y1=box
    W,H=int((x1-x0)*ppm),int((y1-y0)*ppm); cx,cy=(x0+x1)/2,(y0+y1)/2
    cam=ren.GetActiveCamera(); cam.ParallelProjectionOn(); f=r*cx+u*cy; cam.SetFocalPoint(*f); cam.SetPosition(*(f+d*2000)); cam.SetViewUp(*u); cam.SetParallelScale((y1-y0)/2); cam.SetClippingRange(500,3500)
    ren.RemoveAllLights(); ren.AutomaticLightCreationOff()
    for vec,i in((d+.6*u-.5*r,.75*light),(d-.2*u+.9*r,.35*light)):
        L=vtk.vtkLight(); L.SetLightTypeToSceneLight(); L.SetPositional(False); L.SetPosition(*(f+vec*1000)); L.SetFocalPoint(*f); L.SetIntensity(i); ren.AddLight(L)
    w=vtk.vtkRenderWindow(); w.SetOffScreenRendering(1); w.SetMultiSamples(8); w.SetSize(W,H); w.AddRenderer(ren); ren.SetUseDepthPeeling(1) if any(i.get("alpha",1)<1 for i in items) else None; w.SetAlphaBitPlanes(1); w.Render()
    g=vtk.vtkWindowToImageFilter(); g.SetInput(w); g.ReadFrontBufferOff(); g.Update(); o=g.GetOutput(); A=vtk_to_numpy(o.GetPointData().GetScalars()).reshape(H,W,-1)[::-1,:,:3].copy(); w.Finalize()
    M=np.where((A>=254).all(2),0,255).astype(np.uint8); im=Image.fromarray(np.dstack([A,M]))
    return im,(lambda p:(((np.array(p)@r)-x0)*ppm,(y1-(np.array(p)@u))*ppm)),(x0,y0,x1,y1)
extra_lines=[]
