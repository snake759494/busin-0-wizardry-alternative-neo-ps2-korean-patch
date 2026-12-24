"""번역 → PACKDATA.DIG / SLPM_653.78 / ISO 빌드"""
import sys,os,re,json,struct,glob,shutil,time
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import numpy as np
from collections import Counter,defaultdict
from dig import Dig
import evt,tbl,gs,kfont,charset2 as C
from chk import load
ISO='Busin 0 - Wizardry Alternative Neo (Japan) (v2.01).iso'
OUT='Busin 0 - Wizardry Alternative Neo (Korean).iso'
BASE=0x70
D=Dig()
def show(u,cs):
    o=[];pad=[]
    for x in u:
        if x<len(cs):o.append('／' if cs[x]=='/' else cs[x])
        elif x==0xfffe:o.append('/')
        elif x==0xfffd:o.append('|')
        elif 0xffe0<=x<=0xffe7:o.append('<%d>'%(x-0xffe0))
        elif 0xffd0<=x<=0xffd9:pad.append(x)
        else:o.append('{%x}'%x)
    return ''.join(o),pad
U=json.load(open('tr/units.json',encoding='utf8'))
TR={}
for f in sorted(glob.glob('tr/out/*.txt')):TR.update(load(f))
TR.update({int(k):v for k,v in json.load(open('tr/names.json',encoding='utf8')).items()})
if os.path.exists('tr/fix.txt'):TR.update(load('tr/fix.txt'))
KEY={u[1]:TR.get(u[0]) for u in U}
CTL=re.compile(r'\{[0-9a-f]{4}\}|<[0-7]>');TOK=re.compile(r'\{([0-9a-f]{4})\}|<([0-7])>|(.)',re.S)
W=lambda s:len(CTL.sub('',s))
JP=re.compile('[ぁ-ヿ一-龥]')
def wrap(t,w):
    """폭을 넘는 문단만 다시 줄바꿈"""
    L=t.split('/')
    if max(map(W,L))<=w:return t
    out=[];buf=''
    def flush():
        nonlocal buf
        if buf=='':return
        ind=re.match('[ 　]*',buf).group();cur=ind
        for x in buf.strip(' 　').split(' '):
            if cur.strip(' 　') and W(cur)+1+W(x)>w:out.append(cur);cur=ind+x
            else:cur=cur+(' ' if cur.strip(' 　') else '')+x
        out.append(cur);buf=''
    for x in L:
        if not x.strip(' 　'):flush();out.append(x);continue
        if buf and x[0] in ' 　' and not buf[0] in ' 　':flush()
        buf=buf+' '+x.strip(' 　') if buf else x
    flush();return '/'.join(out)
MISS=Counter()
def VW(s):
    """게임이 세는 줄 폭: 반폭 공백은 둘에 하나"""
    y=CTL.sub('',s);return len(y)-y.count(' ')//2
# ---------- 1단계: 모든 텍스트를 번역문으로
EVT={};SYS={};NEW=[]
def lookup(k,wh):
    v=KEY.get(k)
    if v is None and JP.search(k):MISS[wh]+=1
    return v if v is not None else k.lstrip('§')
def repad(t,orig,cs):
    """원문이 줄폭 보정(FFDx)을 쓰면 왼쪽 맞춤+내어쓰기로 다시 계산"""
    o=[]
    for pg in t.split('|'):
        L=pg.split('/');hang=0
        if '{ffc' in pg or len(L)<2:o.append(pg);continue
        R=[]
        for q,x in enumerate(L):
            y=CTL.sub('',x);R.append([hang,x])
            m=re.search('[『「]',y)
            if m and y.rfind('』')<m.start() and y.rfind('」')<m.start() and q<len(L)-1:hang=m.start()+1
            elif '』' in y or '」' in y:hang=0
        mx=max(a+VW(x) for a,x in R)
        if mx>19:
            R=[[1 if a else 0,x] for a,x in R];mx=max(a+VW(x) for a,x in R)
        z=[]
        for a,x in R:
            p=lambda n:'{ffd9}'*(n//10)+('{ffd%d}'%(n%10-1) if n%10 else '')
            z.append(p(a)+x+p(mx-a-VW(x)))
        o.append('/'.join(z))
    return '|'.join(o)
def optpad(t):
    """선택지 줄 끝에 반폭 공백을 채워 폭을 같게(원문처럼 앞이 가지런해짐)"""
    L=t.split('/');K=[q for q,x in enumerate(L) if '{ffc' in x]
    if len(K)<2:return t
    for q in K:L[q]=L[q].rstrip(' ')
    mx=max(VW(L[q]) for q in K)
    for q in K:
        while VW(L[q])<mx:L[q]+=' '
    return '/'.join(L)
for i in evt.EV:
    u,r=evt.segs(D.sub(i,0),D.sub(i,1));S=[]
    for o,l,p in r:
        P=[];m=[]
        s=[int(x) for x in u[o:o+l]];end=s[-1]==0xffff
        for x in s+([] if end else [0xffff]):
            if x==0xffff:
                k,pad=show(m,C.DLG);t=lookup(k,'ev%d'%i)
                if pad and len(t.split('/'))>1:t=repad(t,k,C.DLG)
                t=optpad(t)
                P.append(t);m=[]
            else:m.append(x)
        S.append((o,l,p,P,end))
    EVT[i]=S
norm=lambda t:t.replace('/','')
SEEN={}
for i in list(range(34,50))+[2654]:
    cs=C.GOT if i==2654 else C.MIN
    for j in range(D.E[i][2]):
        v,ss=tbl.parse(D.sub(i,j));T=[];raw=[show(s,cs)[0] for s in ss]
        w=max(max(map(W,t.split('/'))) for t in raw);w=max(w,18) if w>12 else w+2
        for t in raw:
            b=t.rstrip('/');tail=len(t)-len(b)
            k=b
            if i==2654 and norm(b) in SEEN:k=SEEN[norm(b)]
            SEEN.setdefault(norm(b),b)
            x=wrap(lookup('§'+k,'sys%d.%d'%(i,j)),w)
            T.append(x+'/'*tail)
        SYS[i,j]=T
# ---------- 이름 입력판
GRID=json.load(open('tr/grid.json',encoding='utf8')) if os.path.exists('tr/grid.json') else {}
for n,t in enumerate(SYS[37,0]):
    for a,g in GRID.items():
        if t.startswith(a):SYS[37,0][n]=g.replace('　',' ')+t[len(t.rstrip('/')):]
# ---------- 2단계: 코드 배정
SKIP=set('/|')
def chars(ts):
    c=Counter()
    for t in ts:
        for a,b,ch in TOK.findall(t):
            if ch and ch not in SKIP:c[ch]+=1
    return c
cS=chars(t for (i,j),T in SYS.items() if i!=2654 for t in T)
cL=chars(t for (i,j),T in SYS.items() if i==2654 for t in T)
cE=chars(t for S in EVT.values() for s in S for t in s[3])
SUB={0:{'『':'「','』':'」','♪':'~','♥':'','·':'・','~':'～','　':'　','▲':'▲'},}
HAN=lambda c:'가'<=c<='힣'
ELFN={'エミーリア':'에밀리아','リュート':'류트'}
# 1892(동료)·1893(대전 상대) 기본 자료: 리틀엔디언 이름 8칸
DATN={1892:dict(zip('アイリス バスコー エバン フリージア バルテルス ヨッペン フリーダー メラーニエ リディ ヴェーラ エーリカ コンデ イーリス テュルゴー アオイ ベルグラーノ ベルタン ヴァイル ウーリ'.split(),
 '아이리스 바스코 에반 프리지아 바르텔스 요펜 프리더 멜라니에 리디 베라 에리카 콘데 이리스 튀르고 아오이 벨그라노 베르탱 바일 울리'.split())),
 1893:dict(zip('あいうえお ランスロット ガウェイン モルガン ヴィヴィアン マーリン'.split(),'가나다라마 랜슬롯 가웨인 모르간 비비안 메를린'.split()))}
for v in [*ELFN.values(),*DATN[1892].values(),*DATN[1893].values()]:
    for c in v:cS[c]+=1
def base(ch,cs):
    if ch==' ':return 0
    if ch=='　':return None
    if ch=='／':return cs.index('/')
    for c in (ch,{'·':'・','~':'～','-':'-','―':'ー','－':'-','『':'「','』':'」','「':'『','」':'』','♥':'♪'}.get(ch,ch)):
        k=cs.find(c)
        if 0<=k<BASE:return k
    return None
sys_h=[c for c,_ in cS.most_common() if HAN(c)]
print('음절 수: 시스템',len(sys_h),'도서관',sum(map(HAN,cL)),'이벤트',sum(map(HAN,cE)),'전체',len({c for z in(cS,cL,cE) for c in z if HAN(c)}))
CODE={}
slots=[x for x in range(BASE,0x400) if x not in(0x15d,0x206)]
# 이름판 글자는 앞쪽 슬롯(특수 표식 0x15d/0x206 회피)
gridc=[c for g in GRID.values() for c in g if HAN(c)]
order=list(dict.fromkeys(gridc+sys_h))
if len(order)>len(slots):print('!! 시스템 음절 초과',len(order)-len(slots),''.join(order[len(slots):]))
for c,s in zip(order,slots):CODE[c]=s
def assign(cnt,cs,top):
    m={};free=[x for x in range(BASE,top) if x>=0x400 or x not in used_uni]
    for c,_ in cnt.most_common():
        b=base(c,cs)
        if b is not None:m[c]=b
        elif c in CODE:m[c]=CODE[c]
        elif HAN(c) or c in cs or {'♥':'♪'}.get(c,c) in cs:m[c]=free.pop() if free[-1]>=0x400 or 1 else 0
        else:NOG[c]+=1;m[c]=0
    return m
NOG=Counter();used_uni=set(CODE.values())
def assign2(cnt,cs,top):
    m={};free=[x for x in range(0x400,top)]+[x for x in range(BASE,min(top,0x400)) if x not in used_uni and x not in(0x206,0x15d)]
    for c,_ in sorted(cnt.most_common(),key=lambda x:not HAN(x[0])):
        b=base(c,cs)
        if b is not None:m[c]=b
        elif cs is C.MIN and c in '男女':m[c]=0x206 if c=='男' else 0x15d
        elif c in CODE:m[c]=CODE[c]
        elif HAN(c) or c in cs or c=='　':
            if free:m[c]=free.pop(0)
            else:NOG['용량초과'+c]+=1;m[c]=0
        else:NOG[c]+=1;m[c]=0
    return m
MS=assign2(cS,C.MIN,1024);ML=assign2(cL,C.GOT,1536);ME=assign2(cE,C.DLG,1764)
print('없는 글자:',{k:v for k,v in NOG.items() if not JP.search(k)},'일본어',sum(bool(JP.search(k)) for k in NOG))
print('미번역:',sum(MISS.values()),dict(MISS.most_common(12)))
def enc(t,m):
    o=[]
    for a,b,ch in TOK.findall(t):
        if a:o.append(int(a,16))
        elif b:o.append(0xffe0+int(b))
        elif ch=='/':o.append(0xfffe)
        elif ch=='|':o.append(0xfffd)
        else:o.append(m[ch])
    return o
# ---------- 3단계: 데이터 재구성
SUBS={}
for i,S in EVT.items():
    sc=bytearray(D.sub(i,0));tx=[]
    for o,l,p,P,end in S:
        a=len(tx)
        for n,t in enumerate(P):tx+=enc(t,ME)+([0xffff] if end or n<len(P)-1 else [])
        for q,k in p:struct.pack_into('>II',sc,q,a,len(tx)-a)
    SUBS[i,0]=bytes(sc);SUBS[i,1]=np.array(tx,'>u2').tobytes()
for (i,j),T in SYS.items():
    m=ML if i==2654 else MS;n=len(T);off=[];b=[]
    p=2+4*n+2
    for t in T:
        e=enc(t,m)+[0xffff];off.append(p);b+=e;p+=2*len(e)
    SUBS[i,j]=struct.pack('>H',n)+struct.pack('>%dI'%n,*off)+b'\xff\xff'+np.array(b,'>u2').tobytes()
for i,M in DATN.items():
    n=0
    for j in range(D.E[i][2]):
        b=bytearray(D.sub(i,j))
        for jp,ko in M.items():
            raw=np.array([C.MIN.index(c) for c in jp]+[0xffff]*(9-len(jp)),'<u2').tobytes()
            q=b.find(raw[:16])
            if q>=0 and q%2==0:b[q:q+16]=np.array([MS[c] for c in ko]+[0xffff]*(8-len(ko)),'<u2').tobytes();n+=1
        SUBS[i,j]=bytes(b)
    print('이름 자료',i,n,'건')
# 글꼴
def put(sub,k,pix):
    s=bytearray(sub);T,I=gs.parse(sub);t=T[k];o,rw,rh,bl=I[t['pix']]
    n=gs.sw(pix.astype(np.uint8),rw,rh,t['psm'],bytes(s[o:o+rw*rh*4]),tbw=t['tbw']);s[o:o+rw*rh*4]=n;return bytes(s)
def symglyph(orig,cs,c):return orig(cs.index(c))
f=np.load('work/font.npy').copy();o24=f.copy();g24=lambda z,i:z[i//42*24:i//42*24+24,i%42*24:i%42*24+24]
for c,s in list({**{c:CODE[c] for c in CODE},**ME}.items()):
    if s>=BASE:g24(f,s)[:]=kfont.dlg_cell(c) if HAN(c) else g24(o24,0 if c=='　' else C.DLG.index(c))
SUBS[1188,0]=put(D.sub(1188,0),0,f)
for i,m,cs,fn in((2100,MS,C.MIN,kfont.min_cell),(1908,ML,C.GOT,kfont.got_cell)):
    z=np.load('work/f%d.npy'%i).copy();o=z.copy();g=lambda z,x:z[x>>8][(x>>4&15)*16:(x>>4&15)*16+16,(x&15)*16:(x&15)*16+16]
    for c,s in {**CODE,**m}.items():
        if i==2100 and c in '男女':g(z,s)[:]=fn('남' if c=='男' else '여')
        elif s>=BASE:g(z,s)[:]=fn(c) if HAN(c) else g(o,0 if c=='　' else cs.index(c))
    for j in range(len(z)):SUBS[i,j]=put(D.sub(i,j),0,z[j])
# 이미지
if os.path.exists('tools/images.py') and '--noimg' not in sys.argv:
    import images;images.apply(D,SUBS)
# ---------- 4단계: PACKDATA
hdr=125
data=bytearray(D.d[:hdr*2048]);toc=[];pos=min(e[0] for e in D.E if e[0]>=hdr)
data=bytearray(D.d[:pos*2048]);changed={i for i,_ in SUBS}
order=sorted(range(len(D.E)),key=lambda i:D.E[i][0]);parts=[]
newE=[list(e) for e in D.E]
def rebuild(i):
    b=D.raw(i);H=D.subs(i);k=len(H);L=[SUBS.get((i,j),None) or b[o:o+n] for j,(t,n,o,fl) in enumerate(H)]
    p=(16*k+31)&~31;first=min(o for t,n,o,fl in H);p=first
    out=bytearray(b[:first])
    al=16
    for j,(t,n,o,fl) in enumerate(H):
        while len(out)%al:out.append(0)
        struct.pack_into('<4I',out,j*16,t,len(L[j]),len(out),fl);out+=L[j]
    while len(out)%2048:out.append(0)
    return bytes(out)
for i in order:
    a,n,k=D.E[i]
    if a<pos:
        if i in changed:
            r=rebuild(i);assert len(r)<=n*2048,i;data[a*2048:a*2048+len(r)]=r
        continue
    r=rebuild(i) if i in changed else None
    parts.append((i,r))
cur=pos
for i,r in parts:
    z=len(r)//2048 if r is not None else D.E[i][1]
    newE[i]=[cur,z,D.E[i][2]];cur+=z
for i,e in enumerate(newE):struct.pack_into('<3I',data,i*12,*e)
tot=cur*2048;print('PACKDATA',tot,'원본',len(D.d),'차이',tot-len(D.d))
# ---------- 5단계: ELF
elf=bytearray(open('work/ex/SLPM_653.78','rb').read())
o=0x3c93b0
for jp,ko in ELFN.items():
    raw=np.array([C.MIN.index(c) for c in jp]+[0xffff],'<u2').tobytes();q=elf.index(raw,0x3c9300);assert elf.count(raw)==1
    e=[MS[c] for c in ko]+[0xffff];elf[q:q+len(raw)]=np.array(e+[0xffff]*(len(jp)+1-len(e)),'<u2').tobytes()
# 메모리카드 관리 화면 제목(본체 글꼴에 한글이 없어 영문)
for q,jp,en in((0x3f9370,'ＢＵＳＩＮ０中断データ','ＢＵＳＩＮ０ＱＵＩＣＫ'),*((0x3fc750+32*k,'ＢＵＳＩＮ０データ'+n,'ＢＵＳＩＮ０ＤＡＴＡ'+n) for k,n in enumerate('１２３'))):
    jb,eb=jp.encode('cp932'),en.encode('cp932');z=max(len(jb),len(eb))
    assert elf[q:q+z+1]==jb+b'\0'*(z+1-len(jb)),hex(q);elf[q:q+z]=eb.ljust(z,b'\0')
import importlib
if os.path.exists('tools/elfpatch.py'):
    import elfpatch;elfpatch.apply(elf,MS)
# ---------- 6단계: ISO
assert tot<=len(D.d),'PACKDATA가 커짐'
if '--fresh' in sys.argv or not os.path.exists(OUT):shutil.copyfile(ISO,OUT)
with open(OUT,'r+b') as fo:
    fo.seek(16029*2048);fo.write(data)
    for i,r in parts:fo.write(r if r is not None else D.raw(i))
    fo.write(b'\0'*(len(D.d)-tot))
    fo.seek(457143*2048);fo.write(elf)
if os.path.exists('tools/movie.py') and '--nomovie' not in sys.argv:
    import movie;movie.apply(OUT)
json.dump(dict(MS=MS,ML=ML,ME=ME),open('work/codes.json','w',encoding='utf8'),ensure_ascii=False)
print('완료',OUT,os.path.getsize(OUT))
