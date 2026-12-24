import sys,struct
f=open(sys.argv[1],'rb')
def s(n,c=1):f.seek(n*2048);return f.read(c*2048)
r=s(16)[156:190]
def walk(l,n,p):
    d=s(l,(n+2047)//2048);i=0
    while i<n:
        k=d[i]
        if k==0:i=(i//2048+1)*2048;continue
        e=d[i:i+k];i+=k
        nm=e[33:33+e[32]]
        if nm in(b'\0',b'\1'):continue
        a,b=struct.unpack('<I',e[2:6])[0],struct.unpack('<I',e[10:14])[0]
        nm=nm.decode('latin1')
        if e[25]&2:walk(a,b,p+nm+'/')
        else:print(a,b,p+nm)
walk(*[struct.unpack('<I',r[x:x+4])[0] for x in(2,10)],'/')
