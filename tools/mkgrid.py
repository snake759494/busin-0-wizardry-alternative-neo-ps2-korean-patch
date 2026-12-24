import json
from collections import Counter
N={int(k):v for k,v in json.load(open('tr/names.json',encoding='utf8')).items()}
pr=''.join(N[i] for i in range(9564,9664))
must=[c for c in dict.fromkeys(pr) if '가'<=c<='힣']
com='김이박최정강조윤장임한오서신권황안송류전홍고문양손배백허유남심노하곽성차주우구민진지현준영수희경연은혜숙미선재상호동석철기태훈성승원용규섭범창환일형찬빈건율아린다예나윤채가람솔별달해바시라루리로크드스트레이안르카테피파마사자히토타케야코쿠츠모네키무나오세베에엘반제렌론롤브디르벤빌딘단던덴군검룡왕흑천청적월화풍설운산천빛밤꿈흥무도을'
extra=[c for c in dict.fromkeys(com) if c not in must]
L=(must+extra)
print(len(must),len(L))
L=sorted(set(L[:260]));
fill='각간갈감갑개거걸게겐견결계공광교국귀균그근금길난날내넬년녹농눈늘니닉덕데델돌두둥들딜땅또래량러럼려력련령례록뢰료룬률름릭림마막만말망매맥맹머멀메면명목몬몰묘문물';
for c in fill:
    if len(L)<260 and c not in L:L.append(c)
L=sorted(L)
RM='갈거걸겐견결곽넬농늘닉덕딜땅또량럼력롤뢰밤빛셰슌앨왕윤콧쿄쉬';L=[c for c in L if c not in RM];assert len(L)==230,len(L)
print(len(L),''.join(L))
def rows(s,n):return [s[i:i+n] for i in range(0,len(s),n)]
a,b,e,k=L[:90],L[90:180],L[180:190],L[190:230]
def kana(x):
    r=rows(''.join(x),10);return '/'.join(r[:8])+'/'+r[8][:5]+'男男男男男/'+r[8][5:]+'女女女女女'
G={'アイウエオ':kana(a),'あいうえお':kana(b)}
r=rows(''.join(e),10)
G['ABCDE']='ABCDEabcde/FGHIJfghij/KLMNOklmno/PQRSTpqrst/UVWXYuvwxy/Z　　　　z　　　　/1234567890/%s/男男男男男男男男男男/女女女女女女女女女女'%r[0]
r=rows(''.join(k),10)
G['ⅠⅡⅢ']="#$○×+-=／*★/<>・…&%←→!?/'\",.ー～、。「」/()＿　　　　　　　/"+'/'.join(r[:4])+'/男男男男男男男男男男/女女女女女女女女女女'
json.dump(G,open('tr/grid.json','w',encoding='utf8'),ensure_ascii=False,indent=0);print(a[0],a[-1],b[0],b[-1],e[0],k[0])
