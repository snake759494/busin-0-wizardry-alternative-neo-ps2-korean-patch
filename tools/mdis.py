import struct,sys
from capstone import *
s=open('work/ex/SLPM_653.78','rb').read();B=0x100000-0x80
md=Cs(CS_ARCH_MIPS,CS_MODE_MIPS64|CS_MODE_LITTLE_ENDIAN);md.skipdata=True
def w(a):return struct.unpack_from('<I',s,a-B)[0]
def dis(a,n):
    for i in md.disasm(s[a-B:a-B+n*4],a):print('%06x %08x %s %s'%(i.address,w(i.address),i.mnemonic,i.op_str))
if __name__=='__main__':dis(int(sys.argv[1],16),int(sys.argv[2]))
