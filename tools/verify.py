"""완성 ISO 검사: 바꾸지 않은 항목은 원본과 같은지, 목차가 맞는지"""
import mmap,struct,sys
fa=open('Busin 0 - Wizardry Alternative Neo (Japan) (v2.01).iso','rb');A=mmap.mmap(fa.fileno(),0,access=1)
fb=open('Busin 0 - Wizardry Alternative Neo (Korean).iso','rb');B=mmap.mmap(fb.fileno(),0,access=1)
assert len(A)==len(B);P=16029*2048;N=839661568;E=457143*2048;EL=4185776
def same(a,b,n):
    for o in range(0,n,1<<22):
        k=min(1<<22,n-o)
        if A[a+o:a+o+k]!=B[b+o:b+o+k]:return a+o
    return None
print('PACKDATA 앞',same(0,0,P));print('PACKDATA~ELF',same(P+N,P+N,E-P-N));print('ELF 뒤',same(E+EL,E+EL,len(A)-E-EL))
T=lambda M:[struct.unpack_from('<3I',M,P+i*12) for i in range(2883)]
a,b=T(A),T(B);d=[];end=0
for i,(x,y) in enumerate(zip(a,b)):
    assert x[2]==y[2] and (y[0]+y[1])*2048<=N,i
    if x[1]!=y[1] or same(P+x[0]*2048,P+y[0]*2048,x[1]*2048) is not None:d.append(i)
S=sorted((y[0],y[1],i) for i,y in enumerate(b))
ov=[(p,q) for p,q in zip(S,S[1:]) if p[0]+p[1]>q[0]]
print('바뀐 항목',len(d),d);print('겹침',ov[:4]);print('ELF 다른 바이트',sum(p!=q for p,q in zip(A[E:E+EL],B[E:E+EL])))
