"""번역 단위 추출 -> tr/units.json, tr/src/*.txt"""
import sys,re,json,os;sys.path.insert(0,'tools')
from dig import Dig
import evt,tbl,charset2 as C
D=Dig()
def show(u,cs):
    o=[];pad=0
    for x in u:
        if x<len(cs):
            c=cs[x];o.append('／' if c=='/' else c)
        elif x==0xfffe:o.append('/')
        elif x==0xfffd:o.append('|')
        elif 0xffe0<=x<=0xffe7:o.append('<%d>'%(x-0xffe0))
        elif 0xffd0<=x<=0xffd9:pad=1
        else:o.append('{%x}'%x)
    return ''.join(o),pad
U={}   # key -> id
E=[]   # (id, key, speaker, where)
def add(k,sp,wh):
    if not k.strip() or not re.search('[ぁ-ヿ一-龥]',k):return
    if k not in U:U[k]=len(U);E.append([U[k],k,sp,wh])
for i in evt.EV:
    u,r=evt.segs(D.sub(i,0),D.sub(i,1));T={}
    for o,l,p in r:
        for q,k in p:T[q]=(o,l,k)
    Q=sorted(T);sp={};last=None
    for q in Q:
        o,l,k=T[q]
        t=C.dec(u[o:o+l],C.DLG).replace('{ffff}','')
        if k==0x14:last=(q,t)
        elif o not in sp:sp[o]=last[1] if last and q-last[0]<120 else ''
    for o,l,p in r:
        s=[int(x) for x in u[o:o+l]];m=[]
        for x in s+[0xffff]:
            if x==0xffff:
                if m:add(show(m,C.DLG)[0],sp.get(o,'이름'),'%d'%i)
                m=[]
            else:m.append(x)
nE=len(E)
S={}
def norm(t):return t.replace('/','')
for i in list(range(34,50))+[2654]:
    cs=C.GOT if i==2654 else C.MIN
    for j in range(D.E[i][2]):
        for n,s in enumerate(tbl.parse(D.sub(i,j))[1]):
            t=show(s,cs)[0].rstrip('/')
            if i==2654 and norm(t) in S:continue
            S.setdefault(norm(t),t);add('§'+t,'','%d.%d'%(i,j))
print(nE,len(E)-nE,sum(len(e[1]) for e in E[:nE]),sum(len(e[1]) for e in E[nE:]))
if __name__=='__main__':
    os.makedirs('tr/src',exist_ok=True);os.makedirs('tr/out',exist_ok=True)
    json.dump([[e[0],e[1],e[2],e[3]] for e in E],open('tr/units.json','w',encoding='utf8'),ensure_ascii=False)
    # 묶음
    def dump(L,pre,lim):
        P=[[]];c=0
        for e in L:
            if c>lim:P.append([]);c=0
            P[-1].append(e);c+=len(e[1])+4
        for a,p in enumerate(P):
            w=None
            with open('tr/src/%s%02d.txt'%(pre,a),'w',encoding='utf8') as f:
                for e in p:
                    if e[3]!=w:w=e[3];f.write('# --- %s\n'%w)
                    f.write('%d\t%s\t%s\n'%(e[0],e[2],e[1].lstrip('§')))
            print(pre,a,len(p),sum(len(e[1]) for e in p))
    dump(E[:nE],'e',21000);dump(E[nE:],'s',17000)
