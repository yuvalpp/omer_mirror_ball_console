from paths import *
import cadquery as cq
# centring disc: sits in the base's cone, 4.2 mm pilot hole for the middle screw
g=cq.Workplane("XZ").polyline([(2.1,-.3),(30.8,-.3),(30.8,-2.4),(29.2,-4),(2.1,-4)]).close().revolve(360,(0,0,0),(0,1,0))
for a in range(3): g=g.cut(cq.Workplane("XY").circle(7).extrude(-10).translate((17,0,0)).rotate((0,0,0),(0,0,1),a*120))
cq.exporters.export(g,BUILD+"drill_guide.step"); cq.exporters.export(g.rotate((0,0,0),(1,0,0),180).translate((0,0,-.3)),BUILD+"tool-drill-guide.stl"); b=g.val().BoundingBox(); print(b.xlen,b.zmin,b.zmax,g.val().Volume(),g.val().isValid())
