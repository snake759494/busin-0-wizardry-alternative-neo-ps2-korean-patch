# 부신 0 위저드리 얼터너티브 네오 PS2 한글패치

PS2 일본판 **BUSIN 0 Wizardry Alternative NEO (SLPM-65378, v2.01)**용 비공식 한국어 패치입니다. 이벤트 대사·메뉴·아이템과 몬스터 설명·의뢰·그림 글자를 한국어로 바꿨고, PCSX2용 **16:9 와이드 패치**를 함께 제공합니다. 현재 배포판은 **v1.0 (2026-12-24)**입니다.

[패치 다운로드](https://github.com/snake759494/busin-0-wizardry-alternative-neo-ps2-korean-patch/releases/latest) · [16:9 와이드 패치](#169-와이드-패치-pcsx2) · [기술 설명](docs/TECHNICAL.md) · [재빌드](docs/BUILD.md) · [변경 기록](CHANGELOG.md) · [권리 안내](RIGHTS.md)

릴리즈 첨부 파일은 한글패치 **BUSIN0_Wizardry_Alternative_Neo_PS2_KO_v1.0.xdelta**와 와이드 패치 **SLPM-65378_5C2A858B.pnach**(한글판용), **SLPM-65378_AEDB8BB2.pnach**(일본 원본용)입니다. 원본 및 완성 ISO, 추출한 게임 파일, 글꼴 파일, 외부 실행 파일은 포함하지 않습니다.

![타이틀 화면](docs/images/01_title.jpg)

## 게임 소개 및 대상 버전

아틀라스가 2003년 11월 13일 일본에서 낸 3D 던전 RPG입니다(개발 라쿠진). 던전 RPG의 고전 위저드리를 바탕으로 한 「BUSIN」의 두 번째 작품으로, 전작보다 약 400년 전의 이야기를 다룹니다. 주인공을 직접 만들고 동료를 모아 왕국 두한의 **카르만의 미궁**을 탐험하며, 여러 명이 함께 쓰는 전술 **얼라이드 액션**으로 싸웁니다.

## 적용할 원본

| 확인 대상 | 값 |
| --- | --- |
| 원본 파일 | `Busin 0 - Wizardry Alternative Neo (Japan) (v2.01).iso` |
| 원본 크기 | 1,274,544,128 바이트 |
| 원본 MD5 | `48a5639afdf9931913c7dde298dc5349` |
| 원본 SHA-256 | `31c28297a747df1f1193b78b078bb31d7f19e8568899a6f96aabed91ae8faa3d` |
| xdelta 크기 | 2,640,203 바이트 |
| xdelta SHA-256 | `01336d216893ea6415b180de6dbceef255674e03ade6522f0462a874ac4e76c5` |
| 결과 크기 | 1,274,544,128 바이트 |
| 결과 MD5 | `bb6bfb8e4cf47e7e8837fb47fe3bc1ed` |
| 결과 SHA-256 | `55e31f4f8cc9eb2c2ab375a6353a40401e6ba778c938bc23657ade571b762802` |

원본 게임 파일은 사용자가 별도로 준비해야 합니다. 다른 패치가 적용된 ISO 에 덧씌우지 말고 항상 위 원본에 적용하세요. CHD·CSO 는 ISO 로 바꾼 뒤 적용해야 합니다.

## 패치 적용 방법

1. 릴리즈에서 `BUSIN0_Wizardry_Alternative_Neo_PS2_KO_v1.0.xdelta`를 받습니다(약 2.6MB).
2. xdeltaUI 의 **Apply Patch** 탭에서 **Patch** 에 xdelta 파일, **Source File** 에 원본 ISO, **Output File** 에 새 이름(예: `Busin 0 - Wizardry Alternative Neo (Korean).iso`)을 지정하고 **Patch** 를 누릅니다.
3. 결과 ISO 의 해시를 위 표와 비교한 뒤 PCSX2 에서 엽니다.

명령줄에서는 다음과 같이 적용합니다.

```powershell
.\xdelta3.exe -d -s '.\Busin 0 - Wizardry Alternative Neo (Japan) (v2.01).iso' '.\BUSIN0_Wizardry_Alternative_Neo_PS2_KO_v1.0.xdelta' '.\Busin 0 - Wizardry Alternative Neo (Korean).iso'
```

원본·패치·결과 해시를 자동 검사하는 도구도 있습니다(Python 3 필요).

```powershell
python tools/apply_release.py --xdelta '.\xdelta3.exe' --source '.\Busin 0 - Wizardry Alternative Neo (Japan) (v2.01).iso' --patch '.\BUSIN0_Wizardry_Alternative_Neo_PS2_KO_v1.0.xdelta' --output '.\Busin 0 - Wizardry Alternative Neo (Korean).iso'
```

패치판은 원본판 세이브 스테이트를 쓸 수 없습니다. 이어 하기는 게임 안 메모리 카드 저장으로 하세요.

## 16:9 와이드 패치 (PCSX2)

게임 옵션에는 와이드 화면 설정이 없습니다. PCSX2 공식 패치 모음에 일본 원본용 패치(Arapapa 제작)가 있지만 한글판은 CRC 가 달라 적용되지 않습니다. 그래서 **한글판에 맞게 옮기고, 빠져 있던 보조 카메라를 보탠 파일**을 함께 배포합니다. 쓰지 않아도 한글패치는 그대로 작동합니다.

1. 한글판은 `SLPM-65378_5C2A858B.pnach`, 일본 원본은 `SLPM-65378_AEDB8BB2.pnach`를 PCSX2 의 `patches` 폴더에 넣습니다. 파일 이름은 바꾸지 마세요. 폴더는 PCSX2 메뉴 **도구 → 데이터 폴더 열기**로 찾을 수 있고, 설치판은 보통 `문서\PCSX2\patches`, 포터블판은 PCSX2 폴더 안의 `patches` 입니다.
2. PCSX2 게임 목록에서 게임을 오른쪽 클릭 → **속성 → 패치**에서 **Widescreen 16:9**를 켭니다.
3. 게임을 완전히 종료한 뒤 다시 실행합니다. 화면 비율은 패치가 자동으로 16:9 로 바꿉니다.

- **3D 화면**(거리·미궁·전투)은 비율을 유지한 채 좌우가 더 넓게 보입니다.
- **2D 화면**(메뉴·대화창·인물 그림·동영상)은 4:3 그림이라 가로로 늘어나 보입니다. 원래 비율이 더 좋다면 패치를 끄세요.
- 패치 탭에 항목이 없으면 게임 속성의 CRC 가 `5C2A858B`(한글판) 또는 `AEDB8BB2`(일본 원본)인지, 파일이 `patches` 폴더 바로 아래에 있는지 확인하세요.

| | |
| --- | --- |
| ![와이드 비교: 원래 4:3 화면과 16:9 화면](docs/images/13_wide_compare.jpg) | ![와이드: 미궁](docs/images/14_wide_labyrinth.jpg) |
| ![와이드: 전투](docs/images/15_wide_battle.jpg) | |

## 작업 내용과 범위

| 구분 | 내용 |
| --- | --- |
| 이벤트 | 대사·내레이션·선택지 약 8,200줄 |
| 메뉴·전투 | 거리·시설·캠프·전투·옵션·저장/불러오기 문구 |
| 자료 | 아이템·마법·얼라이드 액션·몬스터 이름과 설명, 의뢰, 라이브러리 문서 |
| 이름 입력 | 이름 입력판을 한글 음절로 교체 |
| 그림 글자 | 메뉴·간판·오프닝 글·엔딩 제작진·게임오버. 원본 글자의 위치·크기를 재서 다시 그림 |
| 한국어 처리 | 띄어쓰기 폭 절반, 가운데 맞춤 계산 수정, 선택지 앞줄 맞춤 |
| 타이틀 | 원본 로고를 그대로 두고 아래에 작은 한글 제목 |
| 번역하지 않은 것 | 원본부터 영어인 표기, 메모리 카드 저장 제목(본체 글꼴에 한글이 없어 영어로 표시) |

모든 문장은 기계 번역 없이 직접 번역했습니다. 번역 규칙은 [translation/conventions.md](translation/conventions.md)에 있습니다.

## 스크린샷

| | |
| --- | --- |
| ![주인공 이름 입력](docs/images/02_name_entry.jpg) | ![종족 선택](docs/images/03_race.jpg) |
| ![직업과 능력치 배분](docs/images/04_parameter.jpg) | ![거리에서 갈 곳 고르기](docs/images/05_town.jpg) |
| ![주점 LUNALIGHT](docs/images/06_tavern.jpg) | ![비거 상점](docs/images/07_shop.jpg) |
| ![인물 명감](docs/images/08_people.jpg) | ![캠프 메뉴](docs/images/09_camp.jpg) |
| ![이벤트 대사](docs/images/10_event.jpg) | ![카르만의 미궁](docs/images/11_labyrinth.jpg) |
| ![전투 행동 선택](docs/images/12_battle.jpg) | |

## 검증 범위와 제한

- 원본 ISO → xdelta → 결과 ISO 의 바이트 단위 일치.
- 번역 대상이 아닌 자료가 원본과 같은지, 자료끼리 겹치지 않는지 자동 검사.
- 이벤트 대사 전체를 원문과 대조하고 줄 길이를 자동 검사. 선택지, 실행 중 이름·숫자가 들어가는 글, 줄이 많거나 긴 글은 게임 창에 띄워 확인.
- PCSX2 에서 치트로 이야기를 건너뛰며 거리·시설·미궁·전투·전직·합성·라이브러리·엔딩·게임오버를 확인.
- 와이드 패치는 한글판으로 PCSX2 에서 거리·시설·미궁·전투·공격 연출을 확인. 일본 원본은 패치 값이 적용되는 것과 카메라 코드가 한글판과 같은 것까지 확인했고, 화면별 확인은 하지 않음.

**처음부터 엔딩까지 이어서 플레이하지는 않았고, PS2 실기에서는 확인하지 못했습니다.** 오류 제보에는 패치 버전, PCSX2 버전, 화면과 재현 순서를 적어 주세요. 게임 ISO 나 추출 파일은 첨부하지 마세요.

## 저장소 구성 및 권리

- `translation/`: 한국어 번역과 번역 규칙. 일본어 원문은 뺐고, 도구 안에 글자표와 이름 대조용 일본어만 조금 남아 있음
- `tools/`: 제작·검사 도구와 패치 적용(`apply_release.py`)
- `patches/`: PCSX2용 16:9 와이드 패치
- `docs/`, `validation/`, `LICENSES/`: 문서, 해시 기록, 글꼴 라이선스

이 프로젝트는 공식 한국어판이 아니며 권리자의 지원·승인을 뜻하지 않습니다. [글꼴 출처](docs/FONT_CREDITS.md)와 [권리 안내](RIGHTS.md)를 참고하세요.
