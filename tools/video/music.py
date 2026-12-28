import os; os.chdir(os.path.dirname(os.path.abspath(__file__)))
import numpy as np, wave
from scipy.signal import butter,sosfilt,fftconvolve
SR=48000; d=dict(party1=8.4,lift=8.2,explode=13.6,spin=10.4,lower=13.2,cord=11.2,brain=7.8,party2=8.2); T=sum(d.values()); N=int(T*SR)+SR
st={};a=0
for k,v in d.items(): st[k]=a;a+=v
rng=np.random.default_rng(2); L=np.zeros(N);R=np.zeros(N); drumbus=np.zeros(N)
BPM=112; b=60/BPM; mt=lambda n:440*2**((n-69)/12)
def add(sig,t,pan=0,g=1.):
    i=int(t*SR); j=min(N,i+len(sig)); 
    if i>=N: return
    s=sig[:j-i]*g; L[i:j]+=s*np.cos((pan+1)*np.pi/4)*1.2; R[i:j]+=s*np.sin((pan+1)*np.pi/4)*1.2
def lp(x,f): return sosfilt(butter(2,f/(SR/2),output='sos'),x)
def hp(x,f): return sosfilt(butter(2,f/(SR/2),'high',output='sos'),x)
ch=[[45,57,60,64,71],[41,53,57,60,67],[48,55,60,64,71],[43,55,59,62,69]]  # Am9 Fmaj9 Cmaj7 G6/9
bar=4*b; nb=int(T/bar)+1
full=lambda t:(t<8.2) or (t>=st['party2']-.1) or (st['lower']<=t<st['cord'])
for k in range(nb):
    t0=k*bar; c=ch[k%4]; n=int((bar+1.0)*SR); x=np.arange(n)/SR; e=np.minimum(1,x/.5)*np.minimum(1,np.maximum(0,(bar+1.0-x)/1.0))
    for i,m in enumerate(c[1:]):
        s=sum(((x*mt(m)*(1+dt)+rng.random())%1*2-1) for dt in(-.003,.0028)); add(lp(s,900+350*np.sin(k*.7)),t0,(-.6,.6,-.3,.3)[i],.035)
    bs=np.sin(2*np.pi*mt(c[0])*x)+.25*np.sin(4*np.pi*mt(c[0])*x)
    if full(t0+.05):
        for q in range(8):
            if q%2: y=np.arange(int(.24*SR))/SR; f=mt(c[0]); add((np.sin(2*np.pi*f*y)+.4*np.sin(4*np.pi*f*y))*np.exp(-y*7)*np.minimum(1,y/.004),t0+q*b/2,0,.24)
    else: add(bs*e*np.minimum(1,x/.05),t0,0,.075)
    arp=[c[2]+12,c[4]+12,c[3]+12,c[1]+24,c[4]+12,c[2]+12,c[3]+12,c[4]+12]
    for q in range(8):
        m=arp[(q*3+k)%8]; y=np.arange(int(1.1*SR))/SR; f=mt(m); s=(np.sin(2*np.pi*f*y)+.35*np.sin(2*np.pi*2*f*y)*np.exp(-y*9)+.12*np.sin(2*np.pi*3.01*f*y)*np.exp(-y*16))*np.exp(-y*4.2)*np.minimum(1,y/.003); add(s,t0+q*b/2,(-.5,.5)[q%2],.055)
    for q in range(4):
        t=t0+q*b
        if full(t):
            y=np.arange(int(.32*SR))/SR; add(np.sin(2*np.pi*(46*y+ (120-46)/28*(1-np.exp(-28*y))))*np.exp(-y*9),t,0,.42)
            h=hp(rng.standard_normal(int(.07*SR)),7500)*np.exp(-np.arange(int(.07*SR))/SR*55); add(h,t+b/2,.2,.07)
            if q%2:
                s=hp(lp(rng.standard_normal(int(.16*SR)),6000),1100)*np.exp(-np.arange(int(.16*SR))/SR*26); add(s,t,-.1,.10)
        elif q in(1,3): h=hp(rng.standard_normal(int(.05*SR)),8000)*np.exp(-np.arange(int(.05*SR))/SR*80); add(h,t+b/2,.3,.03)
# quiet motor hum while something is driven
def motor(t,dur,f0,g):
    x=np.arange(int(dur*SR))/SR; e=np.minimum(1,x/.35)*np.minimum(1,np.maximum(0,(dur-x)/.45)); ph=2*np.pi*np.cumsum(f0*(.6+.4*e))/SR
    s=(np.sin(ph)+.5*np.sin(2.01*ph)+.3*np.sin(3.98*ph)+.25*lp(rng.standard_normal(len(x)),2500))*(1+.25*np.sin(2*np.pi*23*x)); add(lp(s,1800)*e,t,.1,g)
motor(st['lift']+1.1,3.7,165,.030); motor(st['spin']+.9,9.2,150,.022); motor(st['lower']+1.6,5.0,175,.036); motor(st['lower']+8.8,3.5,205,.036); motor(st['cord']+3.4,4.6,170,.026)
def whoosh(t,g=.05):
    x=np.arange(int(.9*SR))/SR; s=rng.standard_normal(len(x)); add(lp(hp(s,350),2600)*np.sin(np.pi*x/.9)**3,t-.5,0,g)
for k in list(d)[1:]: whoosh(st[k])
whoosh(st['explode']+1.6,.045); whoosh(st['explode']+12.4,.045)
ir=rng.standard_normal((int(1.8*SR),2))*np.exp(-np.arange(int(1.8*SR))/SR*3.4)[:,None]; 
w=[fftconvolve(hp(c,250),lp(ir[:,i],5000))[:N]*.010 for i,c in enumerate((L,R))]
S=np.stack([L+w[0],R+w[1]],1)[:int(T*SR)]; t=np.arange(len(S))/SR; S*=(np.minimum(1,t/.6)*np.minimum(1,np.maximum(0,(T-t)/1.6)))[:,None]
S=np.tanh(S/np.abs(S).max()*1.6)*.80
wv=wave.open("music.wav","wb"); wv.setnchannels(2); wv.setsampwidth(2); wv.setframerate(SR); wv.writeframes((S*32767).astype('<i2').tobytes()); print(T,np.sqrt((S**2).mean()))
