import struct,mmap
class Dig:
    def __init__(s,p='work/ex/PACKDATA.DIG'):
        s.f=open(p,'rb');s.d=mmap.mmap(s.f.fileno(),0,access=mmap.ACCESS_READ);s.E=[]
        for i in range(85*2048//12):
            e=struct.unpack_from('<3I',s.d,i*12)
            if not e[1]:break
            s.E.append(e)
    def raw(s,i):a,l,k=s.E[i];return s.d[a*2048:(a+l)*2048]
    def subs(s,i):
        b=s.raw(i);k=s.E[i][2]
        return [struct.unpack_from('<4I',b,j*16) for j in range(k)]
    def sub(s,i,j):
        b=s.raw(i);t,n,o,f=struct.unpack_from('<4I',b,j*16);return b[o:o+n]
