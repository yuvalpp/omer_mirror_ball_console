# Builds the 12-sheet drawing set into build/.
import drill_guide
from paths import *
import s1,s2,s3,s4,s6,s10,s11
from sheet import pdf
S=[s1.viewsheet1(),s2.viewsheet2(),s3.viewsheet3(),s4.viewsheet4(),s4.viewsheet5(),s6.viewsheet6(),s6.viewsheet7(),s6.viewsheet8(),s6.viewsheet9(),s10.viewsheet10(),s11.viewsheet_route(),s10.viewsheet11()]
pdf(S,BUILD+"orbit-3.1-drawings-a3.pdf")
