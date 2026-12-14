"""Original, local SVG illustrations for DAYFIT. No geographic coordinates or map API.
The city overview is editorial artwork; the itinerary ribbon is a schematic, not a route.
"""
from __future__ import annotations
from html import escape
from hashlib import sha256
import streamlit as st
from tools import build_schedule_table

# All shapes are original vectors drawn for this project. No remote assets.
CITY = {
    '서울': {'code':'SEOUL','number':'01','subtitle':'도시와 문화 사이를 걷는 하루', 'labels':['경복궁','N서울타워','롯데월드타워'], 'icons':['palace','tower','skyscraper'], 'water':'M-30 205 C145 290 235 110 405 174 S666 280 930 122', 'colors':['#E7B35C','#E27767','#74B8A6']},
    '부산': {'code':'BUSAN','number':'02','subtitle':'바다와 골목이 이어지는 하루', 'labels':['감천문화마을','광안대교','부산타워'], 'icons':['village','bridge','busan_tower'], 'water':'M-40 267 C120 191 238 272 365 244 S590 143 670 170 S825 145 930 42 L930 340 L-40 340Z', 'colors':['#E9B45A','#70B9B7','#E78276']},
    '대전': {'code':'DAEJEON','number':'03','subtitle':'과학과 일상의 발견이 있는 하루', 'labels':['한빛탑','엑스포다리','과학 체험'], 'icons':['hanbit','expo','science'], 'water':'M-20 220 C180 102 243 282 435 205 S655 98 925 190', 'colors':['#E8B759','#8DB8A0','#E48376']},
}

# Icon artwork in a common 100 x 100 coordinate system. Thin ink lines and flat colour.
ART = {
 'palace': '<path d="M9 42 24 34 29 20H71L76 34 91 42 82 46H18Z" fill="var(--iv-teal)"/><path d="M16 59 27 52 30 43H70L73 52 84 59 78 63H22Z" fill="var(--iv-coral)"/><path d="M26 63H74V86H26Z" fill="var(--iv-paper)"/><path d="M33 64V85M45 64V85M55 64V85M67 64V85M18 87H82M11 91H89"/><path d="M37 21 50 12 63 21M28 35H72" fill="none"/>',
 'tower': '<path d="M16 89Q34 63 50 73Q70 63 87 89Z" fill="var(--iv-teal)"/><path d="M45 84 48 39H52L55 84Z" fill="var(--iv-paper)"/><path d="M39 35Q50 30 61 35L58 44H42Z" fill="var(--iv-coral)"/><path d="M44 29H56L59 35H41Z" fill="var(--iv-yellow)"/><path d="M50 29V10M47 15H53M12 90H88"/><path d="M20 67l4-7 4 7M73 66l4-7 4 7" fill="none"/>',
 'skyscraper': '<path d="M35 88Q37 43 48 10Q50 6 52 10Q64 45 66 88Z" fill="var(--iv-paper)"/><path d="M50 12V88M40 40H60M38 51H62M37 63H64M36 75H65"/><path d="M14 89V54H30V89M71 89V65H85V89" fill="var(--iv-teal)"/><path d="M20 61V81M78 71V83M10 90H90"/>',
 'village': '<path d="M8 88Q23 42 53 40T91 88Z" fill="var(--iv-teal)"/><path d="M18 62V86H40V62L29 53Z" fill="var(--iv-yellow)"/><path d="M38 46V69H61V46L49 36Z" fill="var(--iv-coral)"/><path d="M61 60V86H83V60L72 50Z" fill="var(--iv-paper)"/><path d="M49 78V91H64V78L56 72Z" fill="var(--iv-coral)"/><path d="M25 69H33V77H25ZM45 51H54V59H45ZM68 66H76V74H68Z" fill="var(--iv-ink)"/><path d="M13 89H88"/>',
 'bridge': '<path d="M7 71H93V77H7Z" fill="var(--iv-paper)"/><path d="M25 37H33V76H25ZM67 37H75V76H67Z" fill="var(--iv-coral)"/><path d="M29 37Q50 72 71 37M7 70Q18 66 29 37M71 37Q82 65 93 70M39 54V71M50 61V71M61 54V71M14 64V71M86 64V71" fill="none"/><path d="M8 86Q16 81 24 86T40 86T56 86T72 86T88 86" fill="none" stroke="var(--iv-teal)" stroke-width="4"/>',
 'busan_tower': '<path d="M17 89Q31 71 49 78Q68 69 86 89Z" fill="var(--iv-teal)"/><path d="M46 86V36H54V86Z" fill="var(--iv-paper)"/><path d="M33 32Q50 25 67 32L62 43H38Z" fill="var(--iv-coral)"/><path d="M40 29 50 18 60 29Z" fill="var(--iv-yellow)"/><path d="M50 18V10M40 37H60M10 90H90"/>',
 'hanbit': '<path d="M35 88 44 41H56L65 88Z" fill="var(--iv-paper)"/><path d="M50 88V52M41 67H59"/><path d="M29 39Q50 25 71 39L65 49H35Z" fill="var(--iv-yellow)"/><path d="M39 35 50 12 61 35Z" fill="var(--iv-teal)"/><path d="M50 11V5M15 89H85M23 77V88M77 77V88"/>',
 'expo': '<path d="M7 72H93V78H7Z" fill="var(--iv-paper)"/><path d="M15 72Q28 19 50 70Q72 19 85 72" fill="none" stroke="var(--iv-coral)" stroke-width="5"/><path d="M26 48V72M39 48V72M61 48V72M74 48V72"/><path d="M8 87Q18 81 28 87T48 87T68 87T88 87" fill="none" stroke="var(--iv-teal)" stroke-width="4"/>',
 'science': '<circle cx="50" cy="49" r="8" fill="var(--iv-yellow)"/><ellipse cx="50" cy="49" rx="39" ry="17" fill="none" stroke="var(--iv-teal)" stroke-width="3"/><ellipse cx="50" cy="49" rx="39" ry="17" transform="rotate(60 50 49)" fill="none" stroke="var(--iv-coral)" stroke-width="3"/><ellipse cx="50" cy="49" rx="39" ry="17" transform="rotate(-60 50 49)" fill="none"/><circle cx="17" cy="49" r="4" fill="var(--iv-coral)"/><circle cx="70" cy="18" r="4" fill="var(--iv-yellow)"/>',
 'food': '<path d="M14 44H86Q80 76 50 76Q20 76 14 44Z" fill="var(--iv-yellow)"/><path d="M20 49H80M37 77H63M31 85H69"/><path d="M30 35Q22 27 30 18M48 35Q40 27 48 18M66 35Q58 27 66 18" fill="none" stroke="var(--iv-teal)" stroke-width="3"/><path d="M62 46 84 15M69 46 91 20"/>',
 'coffee': '<path d="M22 38H70V60Q70 76 46 76Q22 76 22 60Z" fill="var(--iv-coral)"/><path d="M70 43Q89 40 87 54Q85 66 70 63" fill="none"/><path d="M15 81H85M35 30Q27 23 35 15M53 30Q45 23 53 15"/><path d="M27 44H65" stroke="var(--iv-paper)"/>',
 'culture': '<path d="M12 37 50 15 88 37Z" fill="var(--iv-coral)"/><path d="M18 43H82V50H18ZM22 78H78V85H22Z" fill="var(--iv-yellow)"/><path d="M26 50V78M42 50V78M58 50V78M74 50V78" stroke-width="7" stroke="var(--iv-teal)"/><path d="M12 89H88"/>',
 'activity': '<path d="M20 71 50 23 80 71Z" fill="var(--iv-teal)"/><path d="M39 42 50 23 61 42 55 38 50 44 45 38Z" fill="var(--iv-paper)"/><circle cx="76" cy="24" r="10" fill="var(--iv-yellow)"/><path d="M10 83Q26 75 42 83T74 83T90 83" fill="none" stroke="var(--iv-coral)" stroke-width="4"/>',
 'spot': '<path d="M50 88Q22 57 22 37A28 28 0 0 1 78 37Q78 57 50 88Z" fill="var(--iv-teal)"/><circle cx="50" cy="37" r="11" fill="var(--iv-paper)"/>',
}


def icon_markup(kind: str) -> str:
    return f'<g stroke="var(--iv-ink)" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" fill="none">{ART.get(kind, ART["spot"])}</g>'


def icon_svg(kind: str) -> str:
    return f'<svg viewBox="0 0 100 100" aria-hidden="true" xmlns="http://www.w3.org/2000/svg">{icon_markup(kind)}</svg>'


def city_svg(city: str) -> str:
    c = CITY[city]
    # Deliberately imaginary streets. Landmarks are not geographic pins.
    roads = ''.join(f'<path d="M{x} -20 Q{x-42} 100 {x+35} 175 T{x-5} 340"/>' for x in [50,140,245,345,480,600,720,840])
    roads += ''.join(f'<path d="M-20 {y} Q220 {y-55} 440 {y+8} T930 {y-20}"/>' for y in [30,87,148,215,278])
    blocks = ''.join(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="11" transform="rotate({r} {x} {y})"/>' for x,y,w,h,r in [(30,35,80,40,-12),(184,20,80,43,9),(320,75,76,50,-8),(548,23,115,45,8),(740,48,95,45,-9),(75,245,105,40,-7),(450,257,90,40,8),(687,241,104,45,-8)])
    water = f'<path d="{c["water"]}" fill="var(--iv-water)" opacity=".86"/>' if city=='부산' else f'<path d="{c["water"]}" fill="none" stroke="var(--iv-water)" stroke-width="39" stroke-linecap="round"/>'
    illustrations=[]
    for i,(kind,label,x,y) in enumerate(zip(c['icons'],c['labels'],[155,450,743],[140,128,146])):
        illustrations.append(f'<g transform="translate({x} {y})"><circle r="65" fill="var(--iv-panel)" stroke="var(--iv-line)" stroke-width="1.5"/><circle r="58" fill="{c["colors"][i]}" opacity=".20"/><g transform="translate(-48 -48) scale(.96)">{icon_markup(kind)}</g></g>')
    return (f'<svg viewBox="0 0 900 310" role="img" aria-label="{escape(city)} 도시 테마 일러스트, 실제 지리와 무관" xmlns="http://www.w3.org/2000/svg">'
        '<rect width="900" height="310" rx="18" fill="var(--iv-ground)"/>'
        f'<g fill="var(--iv-park)" opacity=".68">{blocks}</g><g stroke="var(--iv-road)" stroke-width="2.6" fill="none" opacity=".9">{roads}</g>{water}'
        '<g fill="var(--iv-teal)" opacity=".75"><circle cx="52" cy="130" r="6"/><circle cx="70" cy="143" r="4"/><circle cx="580" cy="250" r="6"/><circle cx="598" cy="265" r="4"/><circle cx="856" cy="202" r="5"/></g>'
        '<g stroke="var(--iv-ink)" stroke-width="1.5" fill="none" opacity=".65"><path d="M293 28q6-7 12 0q6-7 12 0M626 77q6-7 12 0q6-7 12 0M829 24q6-7 12 0q6-7 12 0"/></g>'
        + ''.join(illustrations) + '</svg>')


def spot_kind(row: dict) -> str:
    name = str(row.get('장소',''))
    role = str(row.get('일정',''))
    if row.get('데이터') != '가상 데이터':
        for words, kind in [(('경복궁','궁궐','한옥'),'palace'),(('N서울타워','남산타워','N 서울타워'),'tower'),(('롯데월드타워',),'skyscraper'),(('감천문화마을',),'village'),(('광안대교',),'bridge'),(('부산타워',),'busan_tower'),(('한빛탑',),'hanbit'),(('엑스포다리','엑스포교'),'expo'),(('과학관',),'science')]:
            if any(w in name for w in words): return kind
    if '식사' in role: return 'food'
    if '카페' in role: return 'coffee'
    if '체험' in role or '놀거리' in role: return 'activity'
    if '관광' in role: return 'culture'
    return 'spot'


def render_city_overview(city: str, compact: bool=False) -> None:
    c = CITY.get(city)
    if c is None: return
    labels = ''.join(f'<span>{escape(label)}</span>' for label in c['labels'])
    st.html(f'<section class="df-city-visual"><div class="df-map-heading"><div><div class="df-map-kicker">CITY FIELD NOTES / {c["number"]}</div><div class="df-map-title">{c["code"]}<span>.</span></div></div><div class="df-map-sub">{escape(c["subtitle"])}</div></div>{city_svg(city)}<div class="df-map-labels">{labels}</div><div class="df-map-caption">도시를 상징하는 일러스트 · 실제 지리, 장소 위치 및 추천 경로를 나타내지 않습니다.</div></section>')


def render_route_overview(city: str, plan: dict) -> None:
    rows = build_schedule_table([plan]).to_dict('records')
    if not rows: return
    render_city_overview(city)
    cards = []
    for i,row in enumerate(rows):
        virtual = row.get('데이터') == '가상 데이터'
        badge = '<span class="df-map-virtual">가상</span>' if virtual else ''
        cards.append(f'<div class="df-route-stop"><div class="df-route-node">{i+1:02}</div><div class="df-route-icon">{icon_svg(spot_kind(row))}</div><div class="df-route-time">{escape(str(row["시간"]))}</div><div class="df-route-name">{escape(str(row["장소"]))} {badge}</div><div class="df-route-area">{escape(str(row["권역"]))}</div><div class="df-route-price">{int(row["예상비용"]):,}원</div></div>')
    st.html('<section class="df-route-panel"><div class="df-map-kicker">YOUR ROUTE / IN ORDER</div><div class="df-route-title">하루를 잇는 '+str(len(rows))+'개의 스팟</div><div class="df-route-grid">'+''.join(cards)+'</div><div class="df-map-caption">추천 방문 순서 다이어그램 · 실제 지도·길찾기 아님 · 아이콘은 장소 유형을 상징합니다. 이동 여유는 구간별 30분 가정입니다.</div></section>')
    # A real Streamlit control, rather than decorative/clickless HTML buttons.
    digest = sha256(repr((city,plan.get('alternative'),[(r['장소'],r['시간'],r['예상비용']) for r in rows])).encode()).hexdigest()[:14]
    index = st.selectbox('스팟 자세히 보기', list(range(len(rows))), format_func=lambda i: f'{i+1:02} · {rows[i]["장소"]}', key='df_route_'+digest)
    row = rows[index]
    st.html(f'<div class="df-route-detail"><div class="df-route-detail-art">{icon_svg(spot_kind(row))}</div><div><div class="df-map-kicker">STOP {index+1:02} / {escape(str(row["일정"]))}</div><div class="df-route-title">{escape(str(row["장소"]))}</div><div class="df-route-area">{escape(str(row["시간"]))} · {escape(str(row["권역"]))} · {int(row["예상비용"]):,}원</div><div class="df-map-caption">{"가상 시연 데이터 · 실제 방문 불가" if row.get("데이터")=="가상 데이터" else "장소 예시 · 운영 및 비용 정보 방문 전 확인"}</div></div></div>')
