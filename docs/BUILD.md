# 재빌드

준비물: Python 3(numpy, Pillow, opencv-python, capstone), 원본 ISO, 서울한강체·나눔스퀘어네오 글꼴, xdelta3. 저장소 최상위에 원본 ISO 와 글꼴을 둔다.

```powershell
$env:PYTHONUTF8=1
python tools/ext.py        # 원본 ISO 에서 work/ex 추출
python tools/extract.py    # 번역 단위 추출(일본어 원문 대조 자료 생성)
python tools/build.py      # (Korean).iso 생성
python tools/verify.py     # 바뀐 곳·겹침 검사
xdelta3 -e -0 -S none -A -s 'Busin 0 - Wizardry Alternative Neo (Japan) (v2.01).iso' 'Busin 0 - Wizardry Alternative Neo (Korean).iso' BUSIN0_Wizardry_Alternative_Neo_PS2_KO_v1.0.xdelta
python tools/wide.py patches   # 와이드 패치 생성
```

일본어 원문 대조 자료(`tr/units.json`, `tr/src`), 일본어가 짝지어진 이름 사전, 게임에서 뽑은 글꼴 자료는 공개본에서 뺐다. 그래서 이 저장소만으로는 바로 빌드되지 않으며, 제작 방법을 살펴보기 위한 자료다.
