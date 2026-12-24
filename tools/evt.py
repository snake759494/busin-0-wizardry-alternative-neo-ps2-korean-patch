"""이벤트 대본: sub0 스크립트에서 텍스트 참조(op4, op14)를 찾는다."""
import re,struct,numpy as np
EV=list(range(1193,1214))+list(range(1347,1358))
def refs(sc,tx):
    n=len(tx)//2;u=np.frombuffer(tx[:n*2],'>u2');R=[]
    ends=set((np.nonzero(u==0xffff)[0]+1).tolist())|{0}
    for m in re.finditer(rb'(?=\x00\x04(....)(....))',sc,re.S):
        o,l=struct.unpack('>II',m.group(1)+m.group(2))
        if l and o+l<=n:R.append((m.start(),m.start()+2,o,l,4))
    for m in re.finditer(rb'(?=\x00\x14(..)(..)(....)(....))',sc,re.S):
        o,l=struct.unpack('>II',m.group(3)+m.group(4))
        if l and o+l<=n and l<40:R.append((m.start(),m.start()+6,o,l,0x14))
    return u,R,ends
def segs(sc,tx):
    """겹치지 않고 전체를 덮는 (off,len) 목록과, 각 구간을 가리키는 스크립트 위치들"""
    u,R,_=refs(sc,tx);n=len(u)
    from collections import defaultdict
    P=defaultdict(list)
    for a,p,o,l,k in R:P[(o,l)].append((p,k))
    # 가짜 제거: 전체를 덮는 경로를 뒤에서부터 탐색 (FFFF로 끝나거나 이름창 참조 우선)
    S=defaultdict(list)
    for o,l in P:S[o].append(l)
    INF=10**9;best=[INF]*(n+1);nx=[0]*(n+1);best[n]=0
    for o in range(n-1,-1,-1):
        for l in S.get(o,()):
            # 조각이 많은(세밀한) 경로 선호, 길이 비정상은 벌점
            c=best[o+l]+(0 if u[o+l-1]==0xffff or any(k==0x14 for _,k in P[(o,l)]) else 50)+ (5 if (o,l)in((1,1536),(1,1537),(1,6656)) else 0)-0.01
            if c<best[o]:best[o]=c;nx[o]=l
    assert best[0]<INF,'tiling 실패'
    o=0;r=[]
    while o<n:r.append((o,nx[o],P[(o,nx[o])]));o+=nx[o]
    return u,r
