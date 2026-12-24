"""UI 이미지 한글화: 원본 글자의 잉크 영역을 재서 그 안에 한글을 맞춰 그림"""
import numpy as np,sys,os
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from PIL import Image,ImageDraw,ImageFont
import gs
SH='SeoulHangangM.ttf';SB='SeoulHangangB.ttf';SE='SeoulHangangEB.ttf';NS='NanumSquareNeo-bRg.ttf';NB='NanumSquareNeo-cBd.ttf'
SS=8
def ink(px,f):
    F=ImageFont.truetype(f,int(px*SS));b=F.getbbox('한',anchor='ls');return -b[1]/SS,b[3]/SS
def draw(txt,w,h,font,px,shear=0,align='c',space=True,bold=0):
    """w×h 칸 안에 글자(0..1). 폭이 넘치면 가로로만 좁힘"""
    F=ImageFont.truetype(font,int(round(px*SS)))
    adv=[F.getlength(c)*(0.6 if c==' ' else 1) for c in txt]
    b=F.getbbox('한',anchor='ls');hh=b[3]-b[1]
    sh=abs(shear)*hh
    n=len(txt);tot=sum(adv);room=w*SS-sh-tot-2*bold
    gap=0
    if space and room>0 and n>1:gap=min(room/(n-1),px*SS*space*0.32)
    W=int(tot+gap*(n-1)+sh+4*SS+2*bold);im=Image.new('L',(W,h*SS));d=ImageDraw.Draw(im)
    y=(h*SS-hh)/2-b[1];x=2*SS+bold
    for c,a in zip(txt,adv):d.text((x+(a-F.getlength(c))/2,y),c,255,F,anchor='ls',stroke_width=bold);x+=a+gap
    if shear:im=im.transform(im.size,Image.AFFINE,(1,shear,-shear*(h*SS-0)+shear*(h*SS-hh)/2,0,1,0),Image.BICUBIC)
    bb=im.getbbox()
    if not bb:return np.zeros((h,w))
    im=im.crop((bb[0],0,bb[2],h*SS))
    if im.width>w*SS:im=im.resize((w*SS,h*SS),Image.LANCZOS)
    o=Image.new('L',(w*SS,h*SS));r=w*SS-im.width;o.paste(im,(r//2 if align=='c' else 0 if align=='l' else r,0))
    return np.asarray(o,float).reshape(h,SS,w,SS).mean((1,3))/255
def dil(m,r=1):
    for _ in range(r):
        p=np.pad(m,1);m=np.max([p[y:y+m.shape[0],x:x+m.shape[1]] for y in(0,1,2) for x in(0,1,2)],0)
    return m
def dens(a,bg,thr):
    """원본 잉크 마스크"""
    return (a>=thr) if bg==0 else (a<=15-thr)
class Tex:
    def __init__(s,D,SUBS,i,j,k):
        s.S=SUBS;s.key=(i,j);b=SUBS.get((i,j)) or D.sub(i,j);s.sub=b;s.T,s.I=gs.parse(b);s.k=k
        _,s.a=gs.decode(b,s.T,s.I,k);s.a=s.a.copy();s.o=s.a.copy();s.log=[]
    def save(s):
        t=s.T[s.k];b=bytearray(s.sub);o,rw,rh,bl=s.I[t['pix']]
        b[o:o+rw*rh*4]=gs.sw(s.a.astype(np.uint8),rw,rh,t['psm'],bytes(b[o:o+rw*rh*4]),tbw=t['tbw']);s.S[s.key]=bytes(b)
    def wipe(s,bg,keep=()):
        a=s.a.copy();s.a[:]=bg
        for x0,x1,y0,y1 in keep:s.a[y0:y1,x0:x1]=a[y0:y1,x0:x1]
    def item(s,box,txt,bg=0,style='menu',font=SH,scale=1.0,shear=0,align='c',px=None,thr=5,space=1,gain=1.5,bold=0,H=None,erase=True,mix=0):
        x0,y0,x1,y1=[int(round(v)) for v in box];h,w=s.o.shape;x0=max(x0,0);y0=max(y0,0);x1=min(x1,w);y1=min(y1,h)
        c=s.o[y0:y1,x0:x1];m=dens(c,bg,thr)
        if not m.any():print('!! 빈 영역',s.key,box,txt);return
        ys=np.where(m.any(1))[0];xs=np.where(m.any(0))[0]
        a0,a1,b0,b1=xs[0],xs[-1]+1,ys[0],ys[-1]+1
        if erase:s.a[y0:y1,x0:x1]=bg
        if not txt:return
        bh=b1-b0;hh=H or bh
        if px is None:
            t=ink(100,font);px=hh*scale/((t[0]+t[1])/100)
        # 세로: 원본 잉크 중심
        cy=(b0+b1)/2;R=int(np.ceil(px*0.62))+1;top=int(round(cy))-R
        g=draw(txt,a1-a0,2*R,font,px,shear,align,space,bold)
        full=np.zeros(c.shape);
        for q in range(2*R):
            yy=top+q
            if 0<=yy<full.shape[0]:full[yy,a0:a1]=g[q]
        g=np.clip(full*gain,0,1);A=s.a[y0:y1,x0:x1]
        if style=='menu': # 검은 바탕, 어두운 테두리(1~2)
            v=np.rint(g*15).astype(int);out=np.where(dil(v>=4,1),1,0);out=np.maximum(out,np.where(v>=2,v,0))
        elif style=='white':out=15-np.rint(g*15).astype(int)
        elif style=='grad': # 원본의 행별 진하기를 그대로 사용
            L=[]
            for r in c:
                z=r[dens(r,bg,thr)];L.append(np.percentile(z,85 if bg==0 else 15) if len(z)>2 else np.nan)
            L=np.array(L,float);ok=~np.isnan(L);L=np.interp(np.arange(len(L)),np.where(ok)[0],L[ok]);L=np.convolve(np.pad(L,2,'edge'),np.ones(5)/5,'valid')
            z=c[b0:b1][m[b0:b1]]
            if mix:q=np.arange(b0,b1);L=np.polyval(np.polyfit(q,L[b0:b1],1),np.arange(len(L)))
            L=L*(1-mix)+mix*np.percentile(z,85 if bg==0 else 15)
            out=np.rint(bg+(L[:,None]-bg)*g).astype(int)
            if bg==0:out=np.maximum(out,np.where(dil(g>.3),1,0))
        elif style=='outw': # 흰 바탕 + 회색 테두리 + 진한 글자
            core=int(np.percentile(c[dens(c,bg,thr)],8));o1,o2=s.ol
            out=np.full(g.shape,15);out[dil(g>.35,2)>0]=o2;out[dil(g>.35,1)>0]=o1
            out=np.rint(out*(1-g)+core*g).astype(int)
        elif style=='glow': # 먹색 글자 + 흰 빛무리(엔딩 해설): 팔레트가 밝기순이 아니라서 따로 처리
            lum=np.array([15,39,68,96,120,126,156,177,206,232,251]);idx=np.array([4,3,2,1,0,9,8,7,6,5,10])
            out=np.full(g.shape,15);k=g>.2
            for r,v in((4,14),(3,13),(2,12),(1,10)):out[dil(k,r)>0]=v
            q=idx[np.abs((251-236*g)[...,None]-lum).argmin(-1)];out=np.where(g>.05,q,out)
        A[:]=np.clip(out,0,15) if erase else np.where(out>0,out,A)
        s.log.append((x0+a0,y0+b0,x0+a1,y0+b1))
def rows(t,pitch,L,x0,x1,**k):
    for n,s in enumerate(L):
        if s:t.item((x0,n*pitch,x1,(n+1)*pitch),s,**k)
AL1=['W 슬래시','스턴 스매시','홀드 어택','S·J 어택','슬레이 크래시','크로스 케이지 킬','프런트 가드','매직 셸','안티 매직 셸','미러 이미지'],['산개 대형','밀집 대형','견제 사격','엄호 사격','매직 캔슬','브레스 캔슬','백 커버','인터셉트','주문 집중진','브레이크 사일런스']
AL2=['마법 속사','매직 웨폰','마법 협력','집중 공격','백 어택','게일 슬래시','러시','입체 살법','세이크리드 크로스','워프 어택'],['소울 크래시','소닉 소드','범위 공격','페이크 어택','거합 참월진','나이트메어 퀘이크','위크 스매시','더블 브레스']
MENU={1054:(['얼라이드 액션','전후열 교대','일제 도주','각자 행동','공격','방어','마법','마술사 마법','승려 마법','아이템'],['디스펠','위치 교대','도망치기','전체 행동','훔치기','AA 편성']),
1359:(['아이템','마법','스테이터스','대열','AA 편성','의뢰','연금술','오토마타','마법석 합성'],['캠프','마술사 마법','승려 마법','귀중품','합성 소재','감정','AA 편성']),
1360:(['AA 세트','모두 해제','되돌리기','종료','공격계 얼라이드','방어계 얼라이드','마법계 얼라이드','엄호계 얼라이드'],[]),1361:AL1,1362:AL2}
def Q(b,ox,oy,z):return [(b[0]-ox)/z,(b[2]-oy)/z,(b[1]-ox)/z,(b[3]-oy)/z]
import imgdata as G
PRE={'캐릭터·몬스터','필드','모션','메인','배틀','이벤트','던전','이펙트','이그제큐티브'} # 뒤에 '플래너/프로그램' 등이 바로 붙는 낱말
OFF={'이펙트':15,'던전':12,'모션':12,'이벤트':10,'이그제큐티브':6} # 뒤 낱말과 띄울 폭
def apply(D,SUBS,dump=None):
    N={}
    def T(i,j,k=0):t=Tex(D,SUBS,i,j,k);N[i,j,k]=t;return t
    for i,(L,R) in MENU.items():
        t=T(i,0);rows(t,24,L,0,128,px=18.4,space=.4);rows(t,24,R,128,256,px=18.4,space=.4);t.save()
    t=T(1363,0)
    for b,s in G.T1363:t.item(Q(b,1050,10,4),s,px=16.6,align='l',space=.5)
    for b,s in G.R1363:t.item(Q(b,1050,10,4),s,px=19)
    t.save()
    t=T(1365,0)
    for b,s in G.T1365:t.item(Q(b,0,10,4),s,px=14.9,align='l',space=.5)
    for b,s in G.I1365:t.item(Q(b,0,10,4),s,scale=.95,shear=.32,space=.7,thr=5)
    t.save()
    t=T(1367,0)
    for b,s in G.T1367:t.item(Q(b,1050,10,4),s,px=16.8,align='l',space=.5)
    t.save()
    for j in(0,): # 1370.1에는 글자가 없음(메달·달 이름)
        t=T(1370,j)
        for n,s in enumerate(G.REL):
            x=n%5*48;y=122+n//5*48;t.item((x,y,x+48,y+48),s,style='grad',font=SB,px=40,thr=4,gain=1.4)
        t.save()
    t=T(1910,0);plaque(t);t.save()
    t=T(2655,4,9);t.wipe(15,[(0,128,33,64)])
    for b,s in G.A2655:t.item(Q(b,0,0,3),s,bg=15,style='white',font=NB,scale=.9,gain=1.3)
    t.save();t=T(2655,4,10)
    for b,s in G.B2655:t.item(Q(b,400,0,4),s,bg=15,style='white',font=NB,scale=.92,gain=1.3)
    t.save();t=T(2655,4,11);t.item(Q((765,952,0,60),700,0,4),'빨리감기',font=NS,scale=.95,space=0);t.save()
    t=T(2656,1,2)
    for b,s in G.C2656:t.item(Q(b,400,300,4),s,bg=15,style='white',font=NS,scale=.95,gain=1.3)
    t.save()
    t=T(2655,6,0);t.wipe(15)
    for n,(y0,y1) in enumerate(G.LY):
        for x0,x1,s in G.L2655[n]:
            big=x1-x0<100;t.item(((x0-1000)/3,y0/3,(x1-1000)/3,y1/3),s,bg=15,style='grad',font=SE if big else SB,px=30 if big else 23.5,align='r' if big else 'l',thr=4,gain=2.6 if big else 2.4,space=.6,mix=.85 if big else .7)
    t.save()
    for i in(2878,2879):
        t=T(i,1,2 if i==2878 else 10);t.item((168,6,246,82),'완',bg=15,style='grad',font=SB,scale=.95,thr=3);t.save()
    t=T(2878,1,3);t.wipe(15,[(104,248,48,72)])
    for n,L in enumerate(G.NAMES):
        for x0,x1,s in L:t.item((x0/2,n*24,x1/2,n*24+24),s,bg=15,style='white',px=20,space=.4,align='l',H=20)
    t.save();t=T(2878,1,12);t.wipe(15,[(0,38,144,192),(81,160,192,216),(175,207,216,240)])
    for n,L in enumerate(G.ROLES):
        for x0,x1,s in L:t.item((x0/2,n*24,x1/2-OFF.get(s,0),n*24+24),s,bg=15,style='white',px=20,space=.4,align='c' if s=='필드' else 'r' if s in PRE else 'l',H=20)
    t.save();t=T(2880,7);t.wipe(15)
    for n,x0,x1,s in G.OPEN:t.item((x0/2,n*24,x1/2,n*24+24),s,bg=15,style='white',px=20.5,space=.5)
    t.save()
    t=T(2881,7,0);t.wipe(15)
    for r,x0,x1,s in G.E0:t.item((x0/2,r*24,x1/2,r*24+24),s,bg=15,style='glow',px=20,space=.5,thr=6,font=SB)
    t.save();t=T(2881,7,1);t.ol=(8,12);t.wipe(15)
    for r,x0,x1,s in G.E1:t.item(((x0-1030)/2,r*24,(x1-1030)/2,min(r*24+24,512)),s,bg=15,style='outw',px=20,space=.5,thr=8,shear=.2,font=SB)
    t.save();t=T(2881,7,6);t.wipe(15)
    for b,s in G.E6:t.item(Q(b,0,0,3),s,bg=15,style='white',px=20,space=.6,shear=.15 if b[3]<290 else 0)
    t.save();t=T(2882,7);t.wipe(15)
    for b,s in G.OVER:t.item(Q(b,780,0,3),s,bg=15,style='white',px=23,space=.6,shear=.1)
    t.save()
    import imgtown;imgtown.apply(T)
    import imgtitle;imgtitle.apply(T)
    return N
def plaque(t):
    """버튼 6개: 글자 없는 부분의 중앙값으로 빈 판을 만들고 다시 그림"""
    import cv2
    P=[t.o[n*40:n*40+40,:200].astype(float) for n in range(6)]
    B=[(58,130,7,30),(60,130,7,33),(38,155,5,30),(26,168,8,32),(58,130,7,30),(34,168,8,33)]
    M=[]
    for p,(x0,x1,y0,y1) in zip(P,B):
        m=np.zeros(p.shape,bool);m[y0:y1,x0:x1]=1;M.append(m)
    # 글자 획·테두리만 마스크
    K=[]
    for p,m in zip(P,M):
        k=(p<=2)|(p>=11);k=dil(k.astype(np.uint8),1)>0;K.append(k&m)
    for n,(txt,(x0,x1,y0,y1)) in enumerate(zip(['저장','불러오기','옵션','타이틀로 복귀',None,'중단 저장'],B)):
        if not txt:continue
        p=P[n].copy();k=K[n]
        q=np.stack([np.where(K[z],np.nan,P[z]) for z in range(6) if z!=n]);import warnings
        with warnings.catch_warnings():warnings.simplefilter('ignore');med=np.nanmedian(q,0)
        fill=k&~np.isnan(med)
        # 밝기 맞춤
        near=(dil(k.astype(np.uint8),4)>0)&~k&~np.isnan(med);sh=np.mean(p[near]-med[near]) if near.any() else 0
        r=p.copy();r[fill]=med[fill]+sh;hole=(k&~fill).astype(np.uint8)
        if hole.any():r=cv2.inpaint(np.clip(r*17,0,255).astype(np.uint8),hole,3,cv2.INPAINT_TELEA)/17.
        g=cv2.GaussianBlur(r,(0,0),1.0);r=np.where(k,g,r)
        o=t.o[n*40:n*40+40,:200];z=o[y0:y1,x0:x1];d=z<=1;ys=np.where(d.sum(1)>1)[0];xs=np.where(d.sum(0)>0)[0]
        w=xs[-1]-xs[0]+1;cx=x0+(xs[0]+xs[-1]+1)/2;cy=y0+(ys[0]+ys[-1]+1)/2
        W=150;a=draw(txt,W,40,NB,17.5,space=1);a=np.clip(a*1.3,0,1)
        X=int(round(cx-W/2));Y=int(round(cy-20));full=np.zeros((40,200))
        for yy in range(40):
            if 0<=yy+Y<40:full[yy+Y,X:X+W]=a[yy]
        out=r.copy();ol=dil(full>.35,2)>0;out[ol]=12;out=out*(1-full)+1*full
        t.a[n*40:n*40+40,:200]=np.clip(np.rint(out),0,15)
if __name__=='__main__':
    sys.modules['images']=sys.modules['__main__']
    from dig import Dig
    D=Dig();S={};N=apply(D,S);os.makedirs('work/im',exist_ok=True)
    for (i,j,k),t in N.items():
        im=np.hstack([t.o,t.a])*17;m=Image.fromarray(im.astype(np.uint8));z=4 if t.o.shape[1]<=256 else 2;m.resize((m.width*z,m.height*z),0).save('work/im/%d_%d_%d.png'%(i,j,k))
