"""거리·시설 화면 이미지 한글화 (좌표는 텍스처 픽셀)"""
import numpy as np
import images as M
SH,SB,SE,NB,NS=M.SH,M.SB,M.SE,M.NB,M.NS
FAC={(2138,0):(['나가기','모험가 대장','모험가 길드'],[]),
(2138,26):(['나가기','마법석 합성','합성','분해','오토마타','구입','강화','커스터마이즈','브레인 칩','보디 칩'],['핸드 칩','암 칩','레그 칩','숍','구입','매각','연금술 길드',None,'오토마타 구입','오토마타 강화']),
(2141,0):(['나가기','독 치료','마비 치료','석화 치료','공포 치료','사망자 소생','재 소생','사신 정화','살렘 사원'],[]),
(2144,0):(['나가기','숙박하기','모험가의 여관'],[]),
(2147,0):(['나가기','왕국 게시판','의뢰','달성 이력','트랩 게임',None,'연습','게임','경품 교환'],[]),
(2150,0):(['나가기','비거 상점','매입','오더','오더 받기','오더 확인','납품하기','감정','해주'],['가게 관리','점포 정보','창고','창고 관리','창고에 넣기','개장','아르바이트','판매']),
(2153,0):(['나가기','지점','구입','매입','배송','행사','휴게소'],[])}
def ext(t,box,txt,style,font,px,space=.4,align='c',gain=1.5):
    """추가 양식: lite(넓은 밝은 테두리), glow, outb, band, paper, brush"""
    x0,y0,x1,y1=box;o=t.o[y0:y1,x0:x1]
    if style=='band':m=o==5;base=int(np.bincount(o.ravel()).argmax())
    elif style=='paper':m=o<=3
    elif style=='brush':m=o<=2
    else:m=o>0
    ys=np.where(m.any(1))[0];xs=np.where(m.any(0))[0];a0,a1,b0,b1=xs[0],xs[-1]+1,ys[0],ys[-1]+1
    pad={'lite':2,'glow':1,'outb':2}.get(style,0)
    a0+=pad;b0+=pad;a1-=pad+(3 if style=='lite' else 0);b1-=pad+(2 if style=='lite' else 0)
    R=int(px*.62)+2;cy=int(round((b0+b1)/2));g=M.draw(txt,a1-a0,2*R,font,px,0,align,space,0)
    f=np.zeros(o.shape)
    for q in range(2*R):
        y=cy-R+q
        if 0<=y<o.shape[0]:f[y,a0:a1]=g[q]
    g=np.clip(f*gain,0,1);A=t.a[y0:y1,x0:x1]
    if style=='lite':
        d=M.dil(g>.35,2)>0;s=d.copy()
        for k in(1,2):
            z=np.zeros_like(d);z[k:,k:]=d[:-k,:-k];s|=z
        out=np.where(s,14,0);out=np.rint(out*(1-g)+1*g)
    elif style=='glow':
        d=M.dil(g>.3,1)>0;out=np.rint(np.where(d,9,0)*(1-g)+14*g)
    elif style=='outb':
        d=M.dil(g>.3,2)>0;out=np.rint(np.where(d,15,0)*(1-g)+2*g)
    elif style=='band':
        d=M.dil(g>.45,1)>0;out=np.where(g>.5,5,np.where(d,base-1,base))
    elif style=='paper':
        import cv2
        k=M.dil((o<=5).astype(np.uint8),2);r=cv2.inpaint((o*17).astype(np.uint8),k,4,cv2.INPAINT_TELEA)/17.
        rng=np.random.default_rng(7);r=np.where(k>0,r+rng.normal(0,.35,r.shape),o);out=np.rint(r*(1-g)+1*g)
    elif style=='brush':
        s=np.zeros_like(g);s[2:,2:]=g[:-2,:-2];s[1:,1:]=np.maximum(s[1:,1:],g[:-1,:-1]);out=15*(1-s)+4*s;out=np.rint(out*(1-g))
    A[:]=np.clip(out,0,15)
    t.log.append((x0+a0,y0+b0,x0+a1,y0+b1))
def apply(T):
    for (i,j),(L,R) in FAC.items():
        t=T(i,j)
        for x0,x1,C in((0,128,L),(128,256,R)):
            for n,s in enumerate(C):
                if s:t.item((x0,n*24,x1,n*24+24),s,px=18.4,space=.4 if len(s)>2 else 1.6)
        if (i,j)==(2147,0):t.item((4,120,43,143),'주점',px=18.4,space=.3)
        t.save()
    t=T(2124,0)
    for n,s in enumerate(['모험가의 여관','살렘 사원','연금술 길드','비거 상점',None,'모험가 길드','카르만의 미궁','테바이드의 탑']):
        if s:ext(t,(0,n*24,128,n*24+24),s,'lite',SB,17)
    t.a[96:120,0:44]=0;t.a[118:124,140:256]=0
    ext(t,(0,96,38,119),'주점','lite',SB,17,space=.2)
    for n,s in enumerate(['시청 앞','포부르 지구','폴로라 지구','발레 지구','두한 성']):ext(t,(140,n*24,256,n*24+24),s,'lite',SB,17,align='l')
    t.save()
    t=T(1364,0)
    for x,s in((0,'필요'),(32,'전위'),(64,'후위')):ext(t,(x,224,x+32,240),s,'band',NB,15,space=0,gain=1.3)
    t.save()
    t=T(2138,4);x0,y0,x1,y1=440,143,512,164;g=np.zeros((y1-y0,x1-x0)) # 전직 조건: 밝은 글자 + 오른쪽 아래 그림자
    g[:,2:64]=M.draw('전직 조건',62,y1-y0,SE,16.2,.16,'c',.5);g=np.clip(g*1.45,0,1);s=np.zeros_like(g);s[1:,1:]=g[:-1,:-1]
    A=t.a[y0:y1,x0:x1];A[:]=np.rint(np.maximum(s*5,1*(M.dil(g>.3)>0))*(1-g)+13*g);t.log.append((442,146,505,161));t.save()
    t=T(2138,6)
    for n,s in enumerate(['모험가 대장','전직','파티 참가','파티 이탈','등록 말소','대장 교체','신규 등록','개명','구입']):t.item((0,n*24,122,n*24+24),s,px=20.5,space=.4 if len(s)>2 else 3)
    ext(t,(146,75,216,95),'대장 교체','glow',SB,15);ext(t,(146,99,216,119),'정보 전환','glow',SB,15)
    for y,x0,x1,s in((146,139,223,'파티 참가'),(164,139,223,'파티 이탈'),(184,146,215,'등록 말소'),(204,146,215,'대장 교체')):t.item((x0,y,x1,y+20-(y==146)*2),s,px=16.5,space=.4,thr=6)
    t.save()
    t=T(2138,7)
    def W(b,s,**k):t.item(b,s,**dict(dict(bg=15,style='white',px=15.5,space=.5),**k))
    for y0,y1,s in((0,20,'기본 정보'),(24,42,'상세 스탯'),(48,66,'아이템'),(72,92,'마술사 마법'),(96,116,'승려 마법')):W((0,y0,82,y1),s)
    for y0,y1,s in((0,20,'가~립'),(22,42,'마~진'),(42,62,'영문'),(62,82,'기호')):W((92,y0,130,y1),s,space=.2,px=14.5)
    W((86,86,130,108),'결정',px=18)
    for n,s in enumerate(['성별','종족','속성','직업']):W((134,n*20,172,n*20+20),s)
    for n,s in enumerate(['힘','지혜','신앙심','생명력','민첩성','행운','공격력','회피력','방어력']):W((190,79+n*20,245,min(99+n*20,256)),s,align='l')
    t.save()
    t=T(2138,25);t.item((142,174,190,193),'기부금',px=14.5);t.item((142,196,192,219),'전원',px=19,space=1.6);t.save()
    t=T(2138,27);t.item((168,108,250,130),'구입 금액',px=16);t.item((118,216,194,232),'커스 파워',px=14,align='l');t.item((126,232,225,249),'필요 커스 파워',px=14,align='l');t.save()
    t=T(2141,1);t.item((156,171,210,192),'기부금',px=16)
    t.item((146,196,190,219),'전원',px=17,space=1);t.item((142,230,178,250),'전원',px=15.5);t.item((190,229,240,251),'전원',px=17.5,space=1.6);t.save()
    t=T(2144,1);t.item((0,30,64,49),'숙박 금액',px=15);t.save()
    for i,j in((2147,2),(2155,1)):
        t=T(i,j)
        for b,s in(((138,40,180,56),'전환'),((206,40,240,57),'다음'),((96,57,130,73),'결정'),((160,57,192,73),'취소'),((200,57,250,73),'전환')):t.item(b,s,px=14.5)
        t.save()
    for i in(2150,2153):
        t=T(i,1);t.a[138:]=0
        for b,s,p in(((0,115,36,136),'임금',16),((80,118,155,137),'해주 금액',15.5),((159,118,236,137),'감정 금액',15.5),((0,143,76,161),'매입 금액',15.5),((0,167,76,183),'상점 레벨',14.5),((80,167,130,183),'지명도',14.5),((136,167,172,183),'속성',14.5),
        ((0,191,50,208),'통칭',14.5),((55,191,118,208),'매출',14.5),((128,191,162,208),'지점',14.5),((168,189,205,208),'비용',15.5),((0,214,80,233),'구입 금액',16),((90,214,170,233),'숙박 금액',16)):t.item(b,s,px=p)
        t.save();t=T(i,2)
        for y,s in((7,'상점 레벨'),(31,'지명도'),(55,'속성'),(79,'통칭'),(102,'매출'),(151,'지점')):
            ext(t,(22,y,110,y+18),s,'paper',SE,15.5,align='l',gain=1.6)
        t.save();t=T(i,3)
        for y,s in((22,'탐색 스킬'),(46,'생환율'),(70,'트러스트')):ext(t,(22,y,110,y+18),s,'paper',SE,15.5,align='l',gain=1.6)
        t.a[144:154,8:110]=0
        ext(t,(8,156,80,176),'생환율','outb',SE,15,align='l');ext(t,(8,182,90,200),'트러스트','outb',SE,15,align='l')
        t.save()
    t=T(2155,8);ext(t,(0,16,256,98),'경쟁 시작','brush',SE,66,space=.2);t.save()
