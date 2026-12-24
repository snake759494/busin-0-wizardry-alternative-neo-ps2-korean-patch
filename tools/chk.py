import sys,json,re,os
R=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
U={u[0]:u for u in json.load(open(R+'/tr/units.json',encoding='utf8'))}
NM={int(k) for k in json.load(open(R+'/tr/names.json',encoding='utf8'))}
CTL=re.compile(r'\{[0-9a-f]{4}\}|<[0-7]>')
OK=re.compile(r"[가-힣 　!-~…～·♪♥★○×←→▲▼『』「」、。©Ⅰ-Ⅹ／ー・]*$")
def width(s):return len(CTL.sub('',s))
def check(i,t):
    e=[];src=U[i][1];sysm=src.startswith('§');src=src.lstrip('§')
    a,b=sorted(CTL.findall(src)),sorted(CTL.findall(t))
    if a!=b:e.append('제어코드 %s -> %s'%(''.join(a),''.join(b)))
    if src.count('|')!=t.count('|'):e.append('| 개수')
    p=CTL.sub('',t)
    if not OK.match(p):e.append('금지글자 '+''.join(sorted(set(c for c in p if not OK.match(c)))))
    if not p.strip(' /|'):e.append('빈 번역')
    sl=[CTL.sub('',x) for x in re.split(r'[/|]',src)];tl=re.split(r'[/|]',p)
    w=max(map(len,sl))
    if sysm:lim=max(18,w) if (len(sl)>1 or w>12) else min(max(w+1,5),12) if w<=9 else w
    else:lim=max(18,w)
    for x in tl:
        if len(x)>lim:e.append('줄 길이 %d>%d: %s'%(len(x),lim,x))
    for sp,tp in zip(src.split('|'),t.split('|')):
        n,m=sp.count('/')+1,tp.count('/')+1
        mx=max(n,3 if not sysm and n>1 else 2 if not sysm else n)
        if m>mx:e.append('줄 수 %d>%d'%(m,mx))
    return e
def load(f):
    T={}
    for l in open(f,encoding='utf-8-sig'):
        l=l.rstrip('\r\n')
        if not l or l[0]=='#':continue
        a=l.split('\t');T[int(a[0])]=a[-1]
    return T
if __name__=='__main__':
    for n in sys.argv[1:]:
        ids=[int(l.split('\t')[0]) for l in open(R+'/tr/src/%s.txt'%n,encoding='utf8') if l[0]!='#']
        T=load(R+'/tr/out/%s.txt'%n);c=0
        miss=[i for i in ids if i not in T and i not in NM]
        if miss:print(n,'누락',len(miss),miss[:40]);c+=len(miss)
        for i in ids:
            if i in T:
                for x in check(i,T[i]):
                    c+=1
                    if c<80:print(i,x)
        print(n,'총 오류',c)
