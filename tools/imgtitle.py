"""타이틀 로고 아래 작은 한글 제목(원본 로고는 그대로) + 체험판 문구"""
import numpy as np,glob,gs
from PIL import Image,ImageDraw,ImageFont,ImageFilter
F=lambda k:[p for p in glob.glob('SeoulHangang*')if k in p][0]
S=4
def mask(w,h,txt,px,cx,cy,sp=0,font='B'):
    m=Image.new('L',(w*S,h*S));d=ImageDraw.Draw(m);f=ImageFont.truetype(FONT,int(px*S))
    W=sum(f.getlength(c)+sp*S for c in txt)-sp*S;x=cx*S-W/2
    b=f.getbbox('가나다라');y=cy*S-(b[1]+b[3])/2
    for c in txt:d.text((x,y),c,font=f,fill=255);x+=f.getlength(c)+sp*S
    return m
def small(m,w,h):return np.asarray(m.resize((w,h),Image.LANCZOS)).astype(float)/255
def quant(rgba,pal):
    """알파를 곱한 색 + 알파 거리로 가장 가까운 팔레트"""
    p=pal.astype(float);A=p[:,3:]/128;P=np.concatenate([p[:,:3]*A,A*160],1)
    a=rgba[...,3:];Q=np.concatenate([rgba[...,:3]*a,a*160],-1).reshape(-1,4)
    U,v=np.unique(np.rint(Q).astype(np.int32),axis=0,return_inverse=True) # 메모리 절약: 같은 색은 한 번만, 나눠서
    r=np.concatenate([((U[n:n+4096,None].astype(np.float32)-P[None].astype(np.float32))**2).sum(-1).argmin(1) for n in range(0,len(U),4096)])
    return r[v.ravel()].reshape(rgba.shape[:2])
def paint(t,box,lay):
    """lay: [(마스크,색)] 를 차례로 얹어 box 안만 다시 칠함"""
    x0,y0,x1,y1=box;pal=gs.palette(t.sub,t.I[t.T[t.k]['pal']],t.T[t.k]['psm'])
    c=np.zeros((y1-y0,x1-x0,3));al=np.zeros((y1-y0,x1-x0))
    for m,col in lay:
        m=np.clip(m[y0:y1,x0:x1],0,1);n=m+al*(1-m)
        c=np.where(n[...,None]>0,(np.array(col)*m[...,None]+c*(al*(1-m))[...,None])/np.maximum(n,1e-6)[...,None],0);al=n
    q=quant(np.dstack([c,al]),pal);on=al>0.02
    t.a[y0:y1,x0:x1]=np.where(on,q,t.a[y0:y1,x0:x1])
def apply(T):
    global FONT;FONT=F('EB')
    t=T(2101,1);h,w=t.a.shape
    m=mask(w,h,'부신 0  위저드리 얼터너티브 네오',13.5,251.5,187,0.6)
    g=m.filter(ImageFilter.MaxFilter(2*S+1))
    o=small(g.filter(ImageFilter.GaussianBlur(S*.45)),w,h);gl=small(g.filter(ImageFilter.GaussianBlur(S*1.8)),w,h)
    paint(t,(90,176,420,201),[(gl*.75,(150,140,90)),(o,(10,10,10)),(small(m,w,h)*1.15,(245,240,215))]);t.save()
    pal=lambda t:gs.palette(t.sub,t.I[t.T[t.k]['pal']],t.T[t.k]['psm'])
    a,b='체험판','이 체험판은 메모리 카드(PS2)를 지원하지 않습니다'
    for i,j,s,px,sp in((2101,17,a,22,3),(2101,18,b,17,.3),(2122,0,a,22,3),(2119,0,b,17,.3)):
        t=T(i,j);h,w=t.a.shape;p=pal(t)
        if s==a:
            im=p[t.a].astype(float);k=im[...,:3].sum(-1)*im[...,3]>90*3*60
            k=k&(np.arange(w)>205)&(np.arange(w)<305)
            for y in range(h):  # 글자 자리를 양옆 빛무리 색으로 잇기
                x=np.where(k[y])[0]
                if len(x):
                    M=im[y].copy();ok=~k[y]
                    row=np.stack([np.interp(np.arange(w),np.where(ok)[0],M[ok,c])for c in range(4)],-1)
                    row[...,3]/=128;t.a[y,205:305]=quant(row[None],p)[0,205:305]
        else:t.a[:]=quant(np.zeros((1,1,4)),p)[0,0]
        m=mask(w,h,s,px,w/2 if s==a else 257,32,sp);paint(t,(0,4,w,60),[(small(m,w,h)*1.1,(255,255,255))]);t.save()
    demo(T,pal)
def demo(T,pal):
    """체험판 전용 안내(정식판에서는 쓰이지 않음)"""
    import cv2
    t=T(2120,0);h,w=t.a.shape;t.a[:]=quant(np.zeros((1,1,4)),pal(t))[0,0]
    paint(t,(0,4,w,60),[(small(mask(w,h,'이 뒷이야기는 제품판에서 즐겨 주십시오',18,257,33,.5),w,h)*1.1,(230,230,230))]);t.save()
    L=['  이 디스크는 개발 중인 소프트를 바탕으로 만든','체험판을 수록하고 있습니다. 그 때문에 드물게','프로그램 오류가 발생하는 경우가 있으며, 제대로','작동하지 않을 가능성이 있습니다.','  또한 이 체험판은 제품판과 일부 다른 부분도','있으니 양해해 주십시오.','  만일 오작동 등이 일어난 경우에도 디스크는','교환해 드릴 수 없으니 양해해 주십시오.']
    t=T(2118,0);h,w=t.a.shape;P=pal(t);t.a[:]=quant(np.array([[[0,0,0,1.]]]),P)[0,0]
    m=np.zeros((h,w));f=ImageFont.truetype(FONT,int(17*S))
    for n,s in enumerate(L):
        W=sum(f.getlength(c)+.3*S for c in s)/S;m=np.maximum(m,small(mask(w,h,s,17,71+W/2,122+n*32,.3),w,h))
    t.a[:]=quant(np.dstack([np.clip(m*1.1,0,1)[...,None]*np.full(3,215.),np.ones((h,w))]),P);t.save()
    t=T(2121,0);h,w=t.a.shape;P=pal(t);im=P[t.a].astype(float);c=im[...,:3]
    k=np.zeros((h,w),np.uint8);r=c[...,0]-c[...,1:].mean(-1)
    z=np.zeros((h,w),bool);z[238:326,40:392]=1;k[z&((r>28)|(c.sum(-1)>560))]=1
    k=cv2.dilate(k,np.ones((7,7),np.uint8))*z.astype(np.uint8);k[328:350,46:312]=1
    b=cv2.GaussianBlur(cv2.inpaint(c.astype(np.uint8),k,5,cv2.INPAINT_TELEA),(0,0),.8).astype(float)
    b+=np.random.default_rng(3).normal(0,5,(h,w))[...,None];b=np.where(k[...,None]>0,np.clip(b,0,255),c)
    m=mask(w,h,'절찬 발매 중',62,216,283,2);q=mask(w,h,'희망 소비자 가격 6,800엔(세금 별도)',16,179,339,.2);g=lambda m,n,s:np.clip(small(m.filter(ImageFilter.MaxFilter(2*n*S+1)).filter(ImageFilter.GaussianBlur(S*s)),w,h),0,1)[...,None]
    for a,col in((g(m,3,4)*.9,(190,20,20)),(small(m,w,h)[...,None],(252,244,244)),(g(q,1,.6),(10,10,14)),(np.clip(small(q,w,h)*1.15,0,1)[...,None],(235,235,235))):b=b*(1-a)+np.array(col)*a
    n=quant(np.dstack([b,np.ones((h,w))]),P);t.a[:]=np.where((np.abs(b-c).sum(-1)>1),n,t.a);t.save()
