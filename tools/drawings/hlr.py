# STEP -> named bodies; quick inventory
import cadquery as cq, sys, pickle
from OCP.STEPCAFControl import STEPCAFControl_Reader
from OCP.TDocStd import TDocStd_Document
from OCP.TCollection import TCollection_ExtendedString
from OCP.XCAFDoc import XCAFDoc_DocumentTool, XCAFDoc_ShapeTool
from OCP.TDF import TDF_LabelSequence, TDF_Label
from OCP.TDataStd import TDataStd_Name
from OCP.TopLoc import TopLoc_Location
def load(path):
    doc=TDocStd_Document(TCollection_ExtendedString("x")); r=STEPCAFControl_Reader(); r.SetNameMode(True); r.ReadFile(path); r.Transfer(doc)
    st=XCAFDoc_DocumentTool.ShapeTool_s(doc.Main()); out=[]
    def nm(l):
        a=TDataStd_Name()
        return a.Get().ToExtString() if l.FindAttribute(TDataStd_Name.GetID_s(),a) else "?"
    def rec(l,loc,name):
        ref=TDF_Label(); 
        if XCAFDoc_ShapeTool.IsReference_s(l):
            loc=loc.Multiplied(XCAFDoc_ShapeTool.GetLocation_s(l)); n=nm(l); XCAFDoc_ShapeTool.GetReferredShape_s(l,ref); rec(ref,loc,n); return
        if XCAFDoc_ShapeTool.IsAssembly_s(l):
            cs=TDF_LabelSequence(); XCAFDoc_ShapeTool.GetComponents_s(l,cs)
            for i in range(1,cs.Length()+1): rec(cs.Value(i),loc,name)
            return
        s=XCAFDoc_ShapeTool.GetShape_s(l).Moved(loc); out.append((name,nm(l),cq.Shape.cast(s)))
    fs=TDF_LabelSequence(); st.GetFreeShapes(fs)
    for i in range(1,fs.Length()+1): rec(fs.Value(i),TopLoc_Location(),"root")
    return out
if __name__=="__main__":
    for n,p,s in load(sys.argv[1]):
        b=s.BoundingBox(); print(n,"|",p,"|",s.ShapeType(),round(b.xmin,1),round(b.xmax,1),round(b.ymin,1),round(b.ymax,1),round(b.zmin,1),round(b.zmax,1))
