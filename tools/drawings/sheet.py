from paths import *
import base64,io,math,html,re
F="'Open Sans'"
class Sheet:
    W,H=420,297
    def __init__(s,title,scale,no,total,mat="PETG / ABS",note=""):
        s.o=[];s.defs=[];s.title=title;s.scale=scale;s.no=no;s.total=total;s.mat=mat;s.note=note;s.html=[]
    def img(s,im,x,y,w,h,fmt="PNG"):
        b=io.BytesIO(); im.save(b,fmt,**({"quality":93} if fmt=="JPEG" else {})); s.o.append(f'<image x="{x:.2f}" y="{y:.2f}" width="{w:.2f}" height="{h:.2f}" href="data:image/{fmt.lower()};base64,{base64.b64encode(b.getvalue()).decode()}"/>')
    def raw(s,t): s.o.append(t)
    def line(s,x1,y1,x2,y2,w=.18,c="#111",dash=None,m=""): s.o.append(f'<line x1="{x1:.2f}" y1="{y1:.2f}" x2="{x2:.2f}" y2="{y2:.2f}" stroke="{c}" stroke-width="{w}" {f"""stroke-dasharray="{dash}" """ if dash else ""}{m}/>')
    def text(s,x,y,t,sz=3.2,a="middle",rtl=None,w=400,c="#111",rot=None,bg=False):
        heb=any("\u0590"<=ch<="\u05ff" for ch in t) if rtl is None else rtl
        an={"left":"end" if heb else "start","right":"start" if heb else "end","middle":"middle"}[a]
        tr=f' transform="rotate({rot} {x:.2f} {y:.2f})"' if rot else ""
        if heb: t=re.sub(r"[A-Za-z0-9Ø×][A-Za-z0-9Ø×.:+°%/=]*[×Ø:][A-Za-z0-9Ø×.:+°%/=]*[0-9A-Za-z°%]",lambda m:"\u2066"+m.group(0)+"\u2069",t)
        st=' stroke="#fff" stroke-width="1.1" paint-order="stroke" stroke-linejoin="round"' if bg else ""
        s.o.append(f'<text x="{x:.2f}" y="{y:.2f}" font-size="{sz}" font-weight="{w}" fill="{c}" text-anchor="{an}" direction="{"rtl" if heb else "ltr"}" xml:space="preserve"{tr}{st}>{html.escape(t)}</text>')
    def arr(s,x,y,a,c="#111",l=2.4):
        p=[(x,y),(x+l*math.cos(a+.16),y+l*math.sin(a+.16)),(x+l*math.cos(a-.16),y+l*math.sin(a-.16))]; s.o.append(f'<polygon points="{" ".join(f"{u:.2f},{v:.2f}" for u,v in p)}" fill="{c}"/>')
    def dimh(s,x1,x2,y,ya,yb,t,sz=3.2):
        "horizontal dimension at y; extension lines start at ya (x1) and yb (x2)"
        k=1 if y>ya else -1; s.line(x1,ya+k*.8,x1,y+k*1.2); k=1 if y>yb else -1; s.line(x2,yb+k*.8,x2,y+k*1.2)
        if abs(x2-x1)>8: s.line(x1,y,x2,y); s.arr(x1,y,0); s.arr(x2,y,math.pi); s.text((x1+x2)/2,y-1,t,sz,rtl=False,bg=True)
        else: s.line(x1-6,y,x2+6+len(t)*1.8,y); s.arr(x1,y,math.pi); s.arr(x2,y,0); s.text(x2+4,y-1,t,sz,"left",rtl=False,bg=True)
    def dimv(s,y1,y2,x,xa,xb,t,sz=3.2):
        k=1 if x>xa else -1; s.line(xa+k*.8,y1,x+k*1.2,y1); k=1 if x>xb else -1; s.line(xb+k*.8,y2,x+k*1.2,y2)
        if abs(y2-y1)>8: s.line(x,y1,x,y2); s.arr(x,y1,math.pi/2); s.arr(x,y2,-math.pi/2); s.text(x-1,(y1+y2)/2,t,sz,rtl=False,rot=-90,bg=True)
        else: s.line(x,y1-6,x,y2+6); s.arr(x,y1,-math.pi/2); s.arr(x,y2,math.pi/2); s.text(x+1.2,y1-3.2,t,sz,"left",rtl=False,bg=True)
    def lead(s,px,py,tx,ty,t,sz=3.1,side="right",dot=False,w=400):
        "leader from the target to text; side: which way the text runs from the shelf"
        k=1 if side=="right" else -1; s.line(px,py,tx,ty,.2); s.line(tx,ty,tx+k*3,ty,.2)
        if dot: s.o.append(f'<circle cx="{px:.2f}" cy="{py:.2f}" r=".6" fill="#111"/>')
        else: s.arr(px,py,math.atan2(ty-py,tx-px))
        s.text(tx+k*4,ty+1.1,t,sz,"left" if k>0 else "right",w=w,bg=True)
    def balloon(s,x,y,n,px,py,r=4):
        a=math.atan2(py-y,px-x); s.line(x+r*math.cos(a),y+r*math.sin(a),px,py,.22); s.o.append(f'<circle cx="{px:.2f}" cy="{py:.2f}" r=".7" fill="#111"/><circle cx="{x}" cy="{y}" r="{r}" fill="#fff" stroke="#111" stroke-width=".35"/>'); s.text(x,y+1.4,str(n),4,w=600,rtl=False)
    def cl(s,x1,y1,x2,y2): s.line(x1,y1,x2,y2,.15,"#1f6f77","6 1.2 1.2 1.2")
    def table(s,x,y,w,rows,cols,sz=3.1,head=True,rh=None,wbold=()):
        "RTL table drawn as lines; first column at the right. Returns the bottom y"
        rh=rh or sz*1.62; k=w/sum(cols); X=[x+w]
        for c in cols: X.append(X[-1]-c*k)
        if head: s.o.append(f'<rect x="{x}" y="{y}" width="{w}" height="{rh}" fill="#e3eeee"/>')
        for i,r in enumerate(rows):
            for j,c in enumerate(r): s.text(X[j]-1.3,y+i*rh+rh/2+sz*.36,str(c),sz,"right",w=600 if (head and i==0) or j in wbold else 400)
        n=len(rows)
        for i in range(n+1): s.line(x,y+i*rh,x+w,y+i*rh,.3 if i in(0,1,n) else .12,"#333")
        for q in X: s.line(q,y,q,y+n*rh,.3 if q in(X[0],X[-1]) else .12,"#333")
        return y+n*rh
    def notes(s,x,y,w,title,items,sz=3.3):
        t=f'<foreignObject x="{x}" y="{y}" width="{w}" height="200"><div xmlns="http://www.w3.org/1999/xhtml" dir="rtl" class="n" style="font-size:{sz}px"><b>{html.escape(title)}</b><ol>'+"".join("<li>"+re.sub(r"[A-Za-z0-9Ø×][A-Za-z0-9Ø×.:+°%/=]*[×Ø:][A-Za-z0-9Ø×.:+°%/=]*[0-9A-Za-z°%]",lambda m:"\u2066"+m.group(0)+"\u2069",html.escape(i))+"</li>" for i in items)+"</ol></div></foreignObject>"; s.o.append(t)
    def svg(s):
        s.o.append('<rect x="8" y="8" width="404" height="281" fill="none" stroke="#111" stroke-width=".5"/>')
        x,y,w,h=262,267,150,22; s.o.append(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" fill="#fff" stroke="#111" stroke-width=".5"/>')
        for a in(302,342,372): s.line(a,y+11,a,y+h,.25)
        s.line(x,y+11,x+w,y+11,.25)
        s.text(408,y+7.6,s.title,5.2,"right",w=600); s.text(266,y+7.4,"ORBIT 3.1",4.6,"left",rtl=False,w=700,c="#1f6f77")
        for cx,l,v in((282,"גיליון",f"{s.no} / {s.total}"),(322,"קנה מידה",s.scale),(357,"מידות","mm"),(392,"תאריך · גרסה","2026-12-25 · B")): s.text(cx,y+14.6,l,2.4,c="#555"); s.text(cx,y+19.6,v,3.5,w=600)
        return f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 420 297" font-family="{F}"><defs>{"".join(s.defs)}<pattern id="hA" width="1.6" height="1.6" patternUnits="userSpaceOnUse" patternTransform="rotate(45)"><line x1="0" y1="0" x2="0" y2="1.6" stroke="#222" stroke-width=".22"/></pattern><pattern id="hB" width="1.6" height="1.6" patternUnits="userSpaceOnUse" patternTransform="rotate(-45)"><line x1="0" y1="0" x2="0" y2="1.6" stroke="#222" stroke-width=".22"/></pattern><pattern id="hC" width=".9" height=".9" patternUnits="userSpaceOnUse" patternTransform="rotate(45)"><line x1="0" y1="0" x2="0" y2=".9" stroke="#222" stroke-width=".2"/></pattern></defs>{"".join(s.o)}</svg>'
CSS="""@page{size:420mm 297mm;margin:0}*{box-sizing:border-box}body{margin:0;font-family:'Open Sans'}section{width:420mm;height:297mm;page-break-after:always;overflow:hidden}section:last-child{page-break-after:auto}svg{width:420mm;height:297mm;display:block}table{border-collapse:collapse;width:100%;table-layout:fixed;line-height:1.3}th,td{border:.2px solid #333;padding:.55px 1.2px;text-align:right;vertical-align:middle}th{background:#e6efef;font-weight:600}.n{line-height:1.45}.n ol{margin:.8px 0;padding-right:5px;padding-left:0}.n b{font-size:1.15em}"""
def pdf(sheets,out):
    import subprocess,os
    h=BUILD+"sheets.html"; open(h,"w").write(f"<!doctype html><html lang=he><meta charset=utf-8><style>{CSS}</style><body>"+"".join(f"<section>{s.svg()}</section>" for s in sheets)+"</body></html>")
    subprocess.run([CHROME,"--headless","--no-sandbox","--disable-gpu","--no-pdf-header-footer",f"--print-to-pdf={out}","file://"+h],check=True,capture_output=True)
