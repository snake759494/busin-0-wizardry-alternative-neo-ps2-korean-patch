"""PS2 GS 텍스처 언스위즐/스위즐 + 게임 텍스처 컨테이너 파서"""
import numpy as np, struct
from functools import lru_cache
B32=np.array([[0,1,4,5,16,17,20,21],[2,3,6,7,18,19,22,23],[8,9,12,13,24,25,28,29],[10,11,14,15,26,27,30,31]])
B8=B32
B4=np.array([[0,2,8,10],[1,3,9,11],[4,6,12,14],[5,7,13,15],[16,18,24,26],[17,19,25,27],[20,22,28,30],[21,23,29,31]])
C32=np.array([[0,1,4,5,8,9,12,13],[2,3,6,7,10,11,14,15]])
C32=np.vstack([C32+16*i for i in range(4)])
_a=np.array([0,4,16,20,32,36,48,52]);_r0=np.concatenate([_a,_a+2])
_b=np.array([33,37,49,53,1,5,17,21]);_r2=np.concatenate([_b,_b+2])
h=np.vstack([_r0,_r0+8,_r2,_r2+8])
_c=np.array([96,100,112,116,64,68,80,84]);_d=np.array([65,69,81,85,97,101,113,117])
_r4=np.concatenate([_c,_c+2]);_r6=np.concatenate([_d,_d+2])
C8=np.vstack([h,_r4,_r4+8,_r6,_r6+8]);C8=np.vstack([C8,C8+128])
_a=np.array([0,8,32,40,64,72,96,104]);_r0=np.concatenate([_a,_a+2,_a+4,_a+6])
_b=np.array([65,73,97,105,1,9,33,41]);_r2=np.concatenate([_b,_b+2,_b+4,_b+6])
_c=np.array([192,200,224,232,128,136,160,168]);_r4=np.concatenate([_c,_c+2,_c+4,_c+6])
_d=np.array([129,137,161,169,193,201,225,233]);_r6=np.concatenate([_d,_d+2,_d+4,_d+6])
C4=np.vstack([_r0,_r0+16,_r2,_r2+16,_r4,_r4+16,_r6,_r6+16]);C4=np.vstack([C4,C4+256])
P={0:(64,32,8,8,B32,C32),0x13:(128,64,16,16,B8,C8),0x14:(128,128,32,16,B4,C4)}
@lru_cache(None)
def amap(psm,w,h,bw):
    """element index (in units of psm) of each pixel; bw in units of 64px"""
    pw,ph,bx,by,B,C=P[psm]
    y,x=np.mgrid[0:h,0:w]
    ppr=bw*64//pw
    page=(y//ph)*max(ppr,1)+x//pw
    return (page*32+B[(y%ph)//by,(x%pw)//bx])*(8192//32//4*4//4*(256//64)//4*(C.size//64) if 0 else C.size)+C[y%by,x%bx]
def unsw(data,rw,rh,psm,w,h,dbw=None,tbw=None):
    dbw=dbw or max(1,rw//64); tbw=tbw or max(1,w//64)
    m32=amap(0,rw,rh,dbw)
    n=(int(m32.max())//2048+1)*2048
    vram=np.zeros(n,np.uint32);vram[m32]=np.frombuffer(data,np.uint32,rw*rh).reshape(rh,rw)
    if psm==0:return vram[amap(0,w,h,tbw)]
    b=vram.view(np.uint8)
    if psm==0x13:
        m=amap(psm,w,h,tbw);return b[np.minimum(m,b.size-1)]
    if psm==0x14:
        m=amap(psm,w,h,tbw);nb=np.empty(b.size*2,np.uint8);nb[0::2]=b&15;nb[1::2]=b>>4
        return nb[np.minimum(m,nb.size-1)]
def sw(pix,rw,rh,psm,old,dbw=None,tbw=None):
    """pix(h,w) -> CT32 upload bytes, untouched texels keep `old` bytes"""
    h,w=pix.shape;dbw=dbw or max(1,rw//64);tbw=tbw or max(1,w//64)
    m32=amap(0,rw,rh,dbw);n=(int(m32.max())//2048+1)*2048
    vram=np.zeros(n,np.uint32);vram[m32]=np.frombuffer(old,np.uint32,rw*rh).reshape(rh,rw)
    b=vram.view(np.uint8);m=amap(psm,w,h,tbw)
    if psm==0x13:b[m]=pix
    else:
        nb=np.empty(b.size*2,np.uint8);nb[0::2]=b&15;nb[1::2]=b>>4;nb[m]=pix
        b[:]=nb[0::2]|(nb[1::2]<<4)
    return vram[m32].astype(np.uint32).tobytes()
def parse(s):
    n,m=struct.unpack_from('<2I',s)
    if not(0<n<2000 and 0<m<4000) or 16+n*0x64+m*16>len(s):return None
    T=[]
    for i in range(n):
        o=16+i*0x50
        if s[o:o+4]!=b'\x04\x80\0\0':return None
        r=dict((struct.unpack_from('<Q',s,o+16+k*16+8)[0],struct.unpack_from('<Q',s,o+16+k*16)[0]) for k in range(4))
        t=r[6]
        p=16+n*0x50+i*20
        pi,_,_,ci,_,_,w,h=struct.unpack_from('<HHIHHIHH',s,p)
        T.append(dict(tex0=t,psm=t>>20&63,tbw=t>>14&63,tw=1<<(t>>26&15),th=1<<(t>>30&15),w=w,h=h,pix=pi,pal=ci))
    I=[];b=16+n*0x64
    b=(b+3)&~3
    for i in range(m):
        z,off,rw,rh,bl=struct.unpack_from('<IIHHI',s,b+i*16);I.append((b+i*16+off,rw,rh,bl))
    return T,I
def palette(s,im,psm):
    o,rw,rh,bl=im
    c=np.frombuffer(s,np.uint8,rw*rh*4,o).reshape(-1,4)
    if psm==0x13 and len(c)>=256:
        c=c[:256].reshape(8,32,4);c=np.concatenate([c[:,:8],c[:,16:24],c[:,8:16],c[:,24:]],1).reshape(-1,4)
        # CSM1: 위 재배열은 행 단위(8색)로 교환
    return c
def decode(s,T,I,k):
    t=T[k];o,rw,rh,bl=I[t['pix']];d=s[o:o+rw*rh*4]
    a=unsw(d,rw,rh,t['psm'],t['w'],t['h'],tbw=t['tbw'])
    if t['psm']==0:return a.astype('<u4').view(np.uint8).reshape(t['h'],t['w'],4),a
    p=palette(s,I[t['pal']],t['psm'])
    if len(p)<256:p=np.vstack([p,np.zeros((256-len(p),4),np.uint8)])
    return p[a],a
