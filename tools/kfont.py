"""한글 글꼴 3벌 생성. codes: {음절:코드}"""
import numpy as np,struct,sys,os
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from PIL import Image,ImageDraw,ImageFont
import gs
SH='SeoulHangangM.ttf';NS='NanumSquareNeo-bRg.ttf'
SS=8
def glyph(ch,font,px,n,dx=0,dy=0,sx=1.0,shear=0.0,bold=0):
    """n x n 칸의 0..1 농도. 획 기준 고정 배치(자형 상자 = em)."""
    N=n*SS;F=ImageFont.truetype(font,int(round(px*SS)))
    im=Image.new('L',(N*2,N*2));d=ImageDraw.Draw(im)
    d.text((N,N),ch,255,F,anchor='mm',stroke_width=bold)
    # 세로 기준은 '한' 글자의 몸통 중심
    M=(1/sx,shear/sx,N-(N/2)/sx-(N/2)*shear/sx-dx*SS/sx, 0,1,N-N/2-dy*SS)
    im=im.transform((N,N),Image.AFFINE,M,Image.BILINEAR)
    return np.asarray(im,float).reshape(n,SS,n,SS).mean((1,3))/255
def vcenter(font,px):
    F=ImageFont.truetype(font,int(px*SS));b=F.getbbox('한',anchor='mm');return -(b[1]+b[3])/2/SS
def dil(m):
    p=np.pad(m,1);r=np.zeros_like(m)
    for y in(0,1,2):
        for x in(0,1,2):r=np.maximum(r,p[y:y+m.shape[0],x:x+m.shape[1]])
    return r
def dlg_cell(ch):
    a=glyph(ch,SH,21.6,24,dy=vcenter(SH,21.6)-0.2,sx=.98,shear=.2)
    a=np.clip(a*1.45,0,1)
    v=np.rint(a*15).astype(int);out=np.zeros((24,24),np.uint8)
    out[dil((v>=2).astype(int))>0]=1
    out[v>=2]=v[v>=2]
    return out
def small_cell(ch,font,px,gain,bold=0):
    a=np.clip(glyph(ch,font,px,16,dy=vcenter(font,px),bold=bold)*gain,0,1)
    return (15-np.rint(a*15)).astype(np.uint8)
def min_cell(ch):return small_cell(ch,SH,15.6,1.5)
def got_cell(ch):return small_cell(ch,NS,14.6,1.25)
if __name__=='__main__':
    f=np.load('work/font.npy');a=np.load('work/f2100.npy');b=np.load('work/f1908.npy')
    import charset2 as C
    c24=lambda i:f[i//42*24:i//42*24+24,i%42*24:i%42*24+24]
    c16=lambda z,i:z[i>>8][(i>>4&15)*16:(i>>4&15)*16+16,(i&15)*16:(i&15)*16+16]
    J='魔法使いは迷宮へ向かった。レベル12';K='마법사는 미궁으로 향했다. 꿈틀대는 것 뷁'
    def line(t,cs,cf,kf,n):
        o=[]
        for ch in t:
            o.append(cf(cs.index(ch)) if ch in cs else kf(ch) if ch!=' ' else cf(0))
        o+=[cf(0)]*(24-len(o));return np.hstack(o)
    A=np.vstack([line(J,C.DLG,c24,dlg_cell,24),line(K,C.DLG,c24,dlg_cell,24)])*17
    B=np.vstack([line(J,C.MIN,lambda i:c16(a,i),min_cell,16),line(K,C.MIN,lambda i:c16(a,i),min_cell,16),line(J,C.GOT,lambda i:c16(b,i),got_cell,16),line(K,C.GOT,lambda i:c16(b,i),got_cell,16)])
    B=(15-B)*17;W=A.shape[1];B=np.pad(B,((0,0),(0,W-B.shape[1])))
    m=Image.fromarray(np.vstack([A,B]).astype(np.uint8));m.resize((m.width*3,m.height*3),0).crop((0,0,1500,m.height*3)).save('work/kf.png')
