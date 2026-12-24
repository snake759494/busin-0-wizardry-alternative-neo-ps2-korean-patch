"""공백 반폭 패치: 글자 코드 0(공백)은 절반만 전진. 가운데 맞춤용 글자 수는 공백 두 개를 하나로 셈.
전각 공백이 필요한 곳은 빈 글리프 코드를 따로 쓴다."""
import struct
B=0x100000-0x80
R={n:i for i,n in enumerate('zero at v0 v1 a0 a1 a2 a3 t0 t1 t2 t3 t4 t5 t6 t7 s0 s1 s2 s3 s4 s5 s6 s7 t8 t9 k0 k1 gp sp fp ra'.split())}
r=lambda x:R[x]
I=lambda op:lambda rt,rs,im:op<<26|r(rs)<<21|r(rt)<<16|im&0xffff
M=lambda op:lambda rt,im,rs:op<<26|r(rs)<<21|r(rt)<<16|im&0xffff
addiu,andi,sltiu,xori=I(9),I(12),I(11),I(14)
lw,sw,lh,lhu,sh,lbu,sb,ld=M(35),M(43),M(33),M(37),M(41),M(36),M(40),M(55)
X=lambda f:lambda rd,rs,rt:r(rs)<<21|r(rt)<<16|r(rd)<<11|f
addu,subu=X(33),X(35)
srav=lambda rd,rt,sa:r(sa)<<21|r(rt)<<16|r(rd)<<11|7
mult=lambda a,b:r(a)<<21|r(b)<<16|24
div=lambda a,b:r(a)<<21|r(b)<<16|26
mflo=lambda d:r(d)<<11|18
mfhi=lambda d:r(d)<<11|16
mthi=lambda s:r(s)<<21|17
j=lambda t:2<<26|t>>2
jal=lambda t:3<<26|t>>2
bnez=lambda s,n:5<<26|r(s)<<21|n&0xffff
nop=0;jr_ra=0x03e00008
CAVE=0x1ea090
def apply(elf,MS=None):
    cur=[CAVE]
    def w(a,L,end=None):
        if end:L=L+[nop]*((end-a)//4-len(L));assert a+4*len(L)==end,hex(a)
        struct.pack_into('<%dI'%len(L),elf,a-B,*L)
    def cave(L):
        a=cur[0];w(a,L);cur[0]+=4*len(L);assert cur[0]<=CAVE+592;return a
    g=lambda a:struct.unpack_from('<I',elf,a-B)[0]
    assert g(0x3a31a0)==0x8fa300d0 and g(0x303448)==0x0c0c0a6c and g(0x44fc48)==0x87a30120
    # 1) 시스템 글자 전진
    c=cave([lw('v1',0xd0,'sp'),lbu('a0',-2,'s2'),lbu('v0',-1,'s2'),addu('a0','a0','v0'),sltiu('a0','a0',1),srav('v1','v1','a0'),j(0x3a31b8),addu('s1','s1','v1')])
    w(0x3a31a0,[j(c),nop],0x3a31b8)
    # 2) 대사 본문 전진 (s3=배율, s1=글자)
    w(0x309788,[addiu('a0','a0',1),sw('a0',0x1c8,'sp'),addiu('v1','zero',24),mult('v1','s3'),mflo('v1'),addiu('v0','zero',100),nop,div('v1','v0'),mflo('v1'),
      andi('v0','s1',0xffff),sltiu('v0','v0',1),srav('v1','v1','v0'),lh('v0',0x1ce,'sp'),addu('v0','v0','v1'),sh('v0',0x1ce,'sp')],0x3097e0)
    # 3) 이름표·끼워넣기 대사 전진
    w(0x3079bc,[lw('v0',0,'s3'),addiu('v0','v0',1),sw('v0',0,'s3'),lw('v0',0xe0,'sp'),addiu('v1','zero',24),mult('v1','v0'),mflo('v1'),addiu('v0','zero',100),nop,div('v1','v0'),mflo('v1'),
      lhu('v0',0x10,'sp'),sltiu('v0','v0',1),srav('v1','v1','v0'),lh('v0',0,'s2'),addu('v0','v0','v1'),sh('v0',0,'s2')],0x307a00)
    # 4) 대사 줄 폭 계산: 공백은 둘에 하나만 셈
    c=cave([bnez('s2',2),nop,sb('zero',0xa1,'sp'),bnez('a1',6),lbu('v1',0xa1,'sp'),addiu('v0','zero',1),subu('v0','v0','v1'),sb('v0',0xa1,'sp'),jr_ra,nop,j(0x3029b0),nop])
    assert g(0x30344c)>>26==0;w(0x303448,[jal(c)])
    # 5) 시스템 최대 줄 폭
    c=cave([bnez('v1',2),mfhi('a2'),addu('a2','zero','zero'),bnez('a1',6),nop,xori('a2','a2',1),addu('v1','v1','a2'),mthi('a2'),j(0x3a38d0),nop,addiu('v1','v1',1),mthi('a2'),j(0x3a38d0),nop])
    w(0x3a38c8,[j(c),nop])
    # 6) 0x44f7d0 (도서관 등) 전진
    c=cave([lh('a0',0x120,'sp'),lw('v1',0x190,'sp'),lbu('a1',-2,'v1'),lbu('v1',-1,'v1'),addu('v1','v1','a1'),sltiu('v1','v1',1),srav('a0','a0','v1'),lh('v1',0x160,'sp'),addu('v1','v1','a0'),j(0x44fc60),sh('v1',0x160,'sp')])
    w(0x44fc48,[j(c),nop],0x44fc60)
    # 7) 전투 도움말 등 서서히 나타나는 글 (0x3a3f50, s7=글자)
    assert g(0x3a42c8)==0x86a10020 or g(0x3a42c8)>>16==0x86a5,hex(g(0x3a42c8))
    w(0x3a42c8,[lh('a1',0x20,'s5'),lh('a0',0x24,'s5'),addiu('s1','s1',1),addiu('s0','s0',8),addu('v1','a1','a0'),sltiu('a0','s7',1),srav('v1','v1','a0'),addu('s3','s3','v1')],0x3a42f8)
