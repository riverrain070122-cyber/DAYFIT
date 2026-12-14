from tools import load_places
from rag import build_index
from pathlib import Path
import pandas,numpy
p=load_places();d=build_index()
print('DAYFIT V5: 유효 장소',len(p),'개 / 문서 청크',len(d),'개')
print('공개용 교육 가상 데이터입니다. 원본이 아닙니다.')
assert len(p)>0 and len({x['source'] for x in d})>=2
