"""시스템 문자열 표: u16 개수, u32BE 오프셋*개수, u16 FFFF, 문자열들(각각 FFFF로 끝)"""
import struct,numpy as np
def parse(s):
    n=struct.unpack_from('>H',s)[0]
    if not 0<n<5000 or 2+4*n>len(s):return None
    v=list(struct.unpack_from('>%dI'%n,s,2))
    if v[0]<2+4*n or max(v)>len(s) or any(x&1 for x in v):return None
    o=[]
    for x in v:
        u=[];p=x
        while p+2<=len(s):
            c=struct.unpack_from('>H',s,p)[0];p+=2
            if c==0xffff:break
            u.append(c)
        o.append(u)
    return v,o
