"""16:9 와이드 패치(pnach) 생성.  사용: wide.py <출력 폴더>
0x130080 한 곳은 PCSX2 공식 패치 모음(SLPM-65378_AEDB8BB2, Arapapa 제작)의 값이고,
나머지 투영 설정 함수의 같은 상수(가로 배율 1.1 → 0.825)를 이 프로젝트에서 더했다.
한글판은 이 코드를 고치지 않았으므로 원본과 주소가 같고 CRC 만 다르다."""
import sys,os
BASE=[(0x130080,0x3C023F53),(0x130084,0x34423333)]        # 기본 카메라 (Arapapa)
MORE=[(0x13019C,0x3C023F53),(0x1301A0,0x34423333)]        # 근접·원거리 평면을 따로 주는 카메라
def text(ko):
    t='gametitle=BUSIN 0 Wizardry Alternative NEO%s (SLPM-65378)\n\n[Widescreen 16:9]\ngsaspectratio=16:9\nauthor=Arapapa, Claude\ndescription=3D 화면의 좌우 시야를 넓혀 16:9 로 보여 줍니다.\n\n'%(' (Korean)' if ko else '')
    t+='// 기본 카메라 (PCSX2 공식 패치, Arapapa)\n'+''.join('patch=1,EE,2%07X,extended,%08X\n'%x for x in BASE)
    return t+'// 보조 카메라\n'+''.join('patch=1,EE,2%07X,extended,%08X\n'%x for x in MORE)
if __name__=='__main__':
    os.makedirs(sys.argv[1],exist_ok=True)
    for crc,ko in(('5C2A858B',1),('AEDB8BB2',0)):
        open(os.path.join(sys.argv[1],'SLPM-65378_%s.pnach'%crc),'w',encoding='utf8',newline='\n').write(text(ko))
