from __future__ import annotations

import html
import altair as alt
import pandas as pd
import streamlit as st
from tools import _is_activity, build_schedule_table

DESTINATIONS = [
    {
        "city": "서울",
        "code": "SEOUL",
        "subtitle": "고궁·전시·미식·도심 산책",
    },
    {
        "city": "부산",
        "code": "BUSAN",
        "subtitle": "해안·해산물·야경·로컬 코스",
    },
    {
        "city": "대전",
        "code": "DAEJEON",
        "subtitle": "과학·빵지순례·온천·산책",
    },
]

TRAVEL_STYLE_MAP = {
    "맛집": ["식사", "식당", "먹거리"],
    "카페": ["카페", "디저트", "빵"],
    "전시·문화": ["전시", "문화", "역사", "미술"],
    "자연·산책": ["자연", "산책", "공원", "바다"],
    "체험·놀거리": ["체험", "놀거리", "액티비티"],
    "사진 명소": ["사진", "야경", "전망"],
}

TRAVEL_STYLES = list(TRAVEL_STYLE_MAP.keys())

ALTERNATIVE_META = {
    "1안": {
        "tag": "QUALITY",
        "label": "평점 우선",
        "desc": "예산 상한(+7%) 안에서 평점이 높은 조합을 우선합니다.",
    },
    "2안": {
        "tag": "BALANCED",
        "label": "균형형",
        "desc": "목표 예산에 가깝고 가격과 평점의 균형을 맞춘 조합입니다.",
    },
    "3안": {
        "tag": "ECONOMY",
        "label": "절약형",
        "desc": "목표 예산보다 낮은 비용으로 효율적인 일정을 구성합니다.",
    },
}

CATEGORY_ORDER = ["식사", "관광·전시", "놀거리·체험", "카페·휴식"]


def _initial_theme_mode() -> str:
    try:
        if st.context.theme.type == "dark":
            return "dark"
    except Exception:
        pass
    return "light"


def inject_editorial_styles() -> None:
    """Inject Minimal Editorial CSS with live Light/Dark synchronization and responsive layout."""
    initial_mode = _initial_theme_mode()
    if initial_mode == "dark":
        default_vars = """
            --df-bg: #13161D;
            --df-card: #20242E;
            --df-text: #F5F3EE;
            --df-secondary: #A3AAB8;
            --df-accent: #8299FF;
            --df-border: #353944;
            --df-cat-0: #8299FF;
            --df-cat-1: #A3AAB8;
            --df-cat-2: #5B77E6;
            --df-cat-3: #586070;
        """
    else:
        default_vars = """
            --df-bg: #F5F3EE;
            --df-card: #FFFFFF;
            --df-text: #222222;
            --df-secondary: #656861;
            --df-accent: #294BDB;
            --df-border: #D8D6D0;
            --df-cat-0: #294BDB;
            --df-cat-1: #656861;
            --df-cat-2: #5571E3;
            --df-cat-3: #A4A79F;
        """

    art_vars = ("--iv-ground:#26343D;--iv-road:#41515D;--iv-water:#305A70;--iv-park:#354B47;--iv-panel:#202A34;--iv-line:#50606B;--iv-ink:#E9EAE4;--iv-paper:#3B4B58;--iv-teal:#70B9AC;--iv-coral:#E48376;--iv-yellow:#E9B45A;" if initial_mode == "dark" else "--iv-ground:#EAECE1;--iv-road:#FFFFFF;--iv-water:#B4DADD;--iv-park:#C7D6B8;--iv-panel:#FCFAF2;--iv-line:#C9CEC0;--iv-ink:#263946;--iv-paper:#FCFAF2;--iv-teal:#81B6A0;--iv-coral:#E78B79;--iv-yellow:#E9BC63;")
    st.html(
        f"""
        <style>

        :root {{
            {default_vars}
            {art_vars}
            --df-radius: 14px;
        }}

        :root[data-df-theme="light"] {{
            --df-bg: #F5F3EE;
            --df-card: #FFFFFF;
            --df-text: #222222;
            --df-secondary: #656861;
            --df-accent: #294BDB;
            --df-border: #D8D6D0;
            --df-cat-0: #294BDB;
            --df-cat-1: #656861;
            --df-cat-2: #5571E3;
            --df-cat-3: #A4A79F;
        }}

        :root[data-df-theme="dark"] {{
            --df-bg: #13161D;
            --df-card: #20242E;
            --df-text: #F5F3EE;
            --df-secondary: #A3AAB8;
            --df-accent: #8299FF;
            --df-border: #353944;
            --df-cat-0: #8299FF;
            --df-cat-1: #A3AAB8;
            --df-cat-2: #5B77E6;
            --df-cat-3: #586070;
        }}

        html, body, [class*="css"], .stApp {{
            font-family: "Pretendard Variable", "Pretendard", -apple-system, BlinkMacSystemFont, "Apple SD Gothic Neo", "Noto Sans KR", sans-serif !important;
        }}

        .block-container {{
            max-width: 1180px;
            padding-top: 2.25rem;
            padding-bottom: 3.5rem;
        }}

        div[data-testid="stVerticalBlockBorderWrapper"],
        div[data-testid="stHtml"],
        div[data-testid="stVegaLiteChart"],
        .vega-embed {{
            max-width: 100% !important;
        }}

        div[data-testid="stVerticalBlockBorderWrapper"] {{
            border-radius: 14px !important;
            box-shadow: none !important;
        }}

        .stButton > button, div[data-baseweb="select"] > div, input, textarea {{
            border-radius: 14px !important;
            box-shadow: none !important;
        }}

        /* Header bar */
        .df-topbar {{
            display: flex;
            justify-content: space-between;
            align-items: baseline;
            gap: 12px 16px;
            padding-bottom: 14px;
            border-bottom: 1px solid var(--df-border);
            margin-bottom: 8px;
            flex-wrap: wrap;
        }}

        .df-wordmark-wrap {{
            display: flex;
            align-items: baseline;
            gap: 12px;
            flex-wrap: wrap;
        }}

        .df-wordmark {{
            font-size: 1.25rem;
            font-weight: 700;
            letter-spacing: -0.02em;
            color: var(--df-text);
            line-height: 1.2;
        }}

        .df-wordmark-dot {{
            color: var(--df-accent);
        }}

        .df-slogan {{
            font-size: 0.85rem;
            color: var(--df-secondary);
            letter-spacing: 0.01em;
        }}

        .df-topbar-right {{
            display: flex;
            align-items: center;
            gap: 12px;
            flex-wrap: wrap;
            font-size: 0.78rem;
            color: var(--df-secondary);
            letter-spacing: 0.04em;
        }}

        .df-theme-pill {{
            border: 1px solid var(--df-border);
            background: var(--df-card);
            color: var(--df-secondary);
            border-radius: 14px;
            padding: 3px 9px;
            font-size: 0.75rem;
            letter-spacing: 0;
        }}

        /* Hero */
        .df-hero {{
            margin-top: 8px;
            margin-bottom: 12px;
        }}

        .df-hero-kicker {{
            font-size: 0.75rem;
            font-weight: 600;
            letter-spacing: 0.08em;
            text-transform: uppercase;
            color: var(--df-accent);
            margin-bottom: 8px;
        }}

        .df-hero-title {{
            font-size: clamp(1.6rem, 2.8vw, 2.2rem);
            font-weight: 700;
            letter-spacing: -0.025em;
            line-height: 1.25;
            color: var(--df-text);
            margin: 0 0 8px 0;
            word-break: keep-all;
        }}

        .df-hero-sub {{
            font-size: 1rem;
            color: var(--df-secondary);
            margin: 0;
            line-height: 1.5;
            word-break: keep-all;
        }}

        /* Section labels */
        .df-section-head {{
            display: flex;
            justify-content: space-between;
            align-items: baseline;
            gap: 8px 12px;
            margin: 14px 0 4px 0;
            padding-bottom: 8px;
            border-bottom: 1px solid var(--df-border);
            flex-wrap: wrap;
        }}

        .df-section-title {{
            font-size: 0.82rem;
            font-weight: 700;
            letter-spacing: 0.08em;
            text-transform: uppercase;
            color: var(--df-text);
        }}

        .df-section-note {{
            font-size: 0.82rem;
            color: var(--df-secondary);
            word-break: keep-all;
        }}

        /* Destination cards */
        .df-dest-card {{
            background: var(--df-card);
            border: 1px solid var(--df-border);
            border-radius: 14px;
            padding: 14px 16px;
        }}

        .df-dest-card.is-selected {{
            border-color: var(--df-accent);
            box-shadow: inset 0 0 0 1px var(--df-accent);
        }}

        .df-dest-code {{
            font-size: 0.72rem;
            font-weight: 600;
            letter-spacing: 0.08em;
            color: var(--df-secondary);
            margin-bottom: 4px;
        }}

        .df-dest-card.is-selected .df-dest-code {{
            color: var(--df-accent);
        }}

        .df-dest-name {{
            font-size: 1.15rem;
            font-weight: 700;
            color: var(--df-text);
            margin-bottom: 4px;
        }}

        .df-dest-sub {{
            font-size: 0.84rem;
            color: var(--df-secondary);
            line-height: 1.4;
            word-break: keep-all;
        }}

        /* Condition summary strip */
        .df-summary-strip {{
            background: var(--df-card);
            border: 1px solid var(--df-border);
            border-radius: 14px;
            padding: 12px 16px;
            display: flex;
            flex-direction: column;
            gap: 6px;
        }}

        .df-summary-label {{
            font-size: 0.74rem;
            font-weight: 600;
            letter-spacing: 0.06em;
            text-transform: uppercase;
            color: var(--df-secondary);
        }}

        .df-summary-text {{
            font-size: 0.92rem;
            color: var(--df-text);
            line-height: 1.5;
            word-break: keep-all;
            overflow-wrap: anywhere;
        }}

        .df-budget-rule-note {{
            font-size: 0.83rem;
            color: var(--df-secondary);
            padding: 10px 14px;
            border-left: 2px solid var(--df-accent);
            background: var(--df-card);
            border-top: 1px solid var(--df-border);
            border-right: 1px solid var(--df-border);
            border-bottom: 1px solid var(--df-border);
            border-radius: 0 14px 14px 0;
            line-height: 1.5;
            word-break: keep-all;
        }}

        .df-budget-rule-note strong {{
            color: var(--df-text);
        }}

        /* Drift notice */
        .df-drift-banner {{
            border: 1px solid var(--df-accent);
            background: var(--df-card);
            border-radius: 14px;
            padding: 12px 16px;
            font-size: 0.9rem;
            color: var(--df-text);
            line-height: 1.55;
            word-break: keep-all;
            overflow-wrap: anywhere;
        }}

        /* Comparison cards */
        .df-alt-card {{
            background: var(--df-card);
            border: 1px solid var(--df-border);
            border-radius: 14px;
            padding: 18px;
        }}

        .df-alt-card.is-selected {{
            border-color: var(--df-accent);
            box-shadow: inset 0 0 0 1px var(--df-accent);
        }}

        .df-alt-header {{
            display: flex;
            justify-content: space-between;
            align-items: center;
            gap: 8px;
            margin-bottom: 8px;
        }}

        .df-alt-tag {{
            font-size: 0.72rem;
            font-weight: 700;
            letter-spacing: 0.08em;
            color: var(--df-secondary);
        }}

        .df-alt-card.is-selected .df-alt-tag {{
            color: var(--df-accent);
        }}

        .df-alt-badge {{
            font-size: 0.72rem;
            padding: 2px 8px;
            border-radius: 14px;
            border: 1px solid var(--df-border);
            color: var(--df-secondary);
            white-space: nowrap;
        }}

        .df-alt-card.is-selected .df-alt-badge {{
            border-color: var(--df-accent);
            color: var(--df-accent);
            font-weight: 600;
        }}

        .df-alt-title {{
            font-size: 1.05rem;
            font-weight: 700;
            color: var(--df-text);
            margin-bottom: 10px;
        }}

        .df-alt-cost {{
            font-size: 1.55rem;
            font-weight: 700;
            letter-spacing: -0.02em;
            color: var(--df-text);
            line-height: 1.2;
        }}

        .df-alt-delta {{
            font-size: 0.84rem;
            color: var(--df-secondary);
            margin: 4px 0 14px 0;
        }}

        .df-alt-grid {{
            display: grid;
            grid-template-columns: repeat(3, minmax(0, 1fr));
            gap: 8px;
            padding: 10px 0;
            border-top: 1px solid var(--df-border);
            border-bottom: 1px solid var(--df-border);
            margin-bottom: 12px;
        }}

        .df-alt-stat-label {{
            font-size: 0.72rem;
            color: var(--df-secondary);
            margin-bottom: 2px;
        }}

        .df-alt-stat-val {{
            font-size: 0.92rem;
            font-weight: 600;
            color: var(--df-text);
        }}

        .df-alt-desc {{
            font-size: 0.83rem;
            color: var(--df-secondary);
            line-height: 1.45;
            min-height: 2.8em;
            word-break: keep-all;
        }}

        .df-chart-legend {{
            display: flex;
            align-items: center;
            gap: 16px;
            flex-wrap: wrap;
            font-size: 0.8rem;
            color: var(--df-secondary);
            margin-bottom: 4px;
        }}

        .df-legend-item {{
            display: inline-flex;
            align-items: center;
            gap: 6px;
        }}

        .df-legend-swatch {{
            width: 10px;
            height: 10px;
            border-radius: 2px;
            display: inline-block;
        }}

        .df-legend-dash {{
            width: 14px;
            height: 0;
            border-top: 2px dashed var(--df-accent);
            display: inline-block;
        }}

        /* Vertical timeline */
        .df-timeline {{
            position: relative;
            padding-left: 22px;
            margin-top: 4px;
        }}

        .df-timeline::before {{
            content: "";
            position: absolute;
            left: 6px;
            top: 8px;
            bottom: 8px;
            width: 1px;
            background: var(--df-border);
        }}

        .df-tl-item {{
            position: relative;
            background: var(--df-card);
            border: 1px solid var(--df-border);
            border-radius: 14px;
            padding: 14px 16px;
            margin-bottom: 6px;
        }}

        .df-tl-dot {{
            position: absolute;
            left: -20px;
            top: 18px;
            width: 9px;
            height: 9px;
            border-radius: 50%;
            background: var(--df-accent);
            border: 2px solid var(--df-bg);
        }}

        .df-tl-top {{
            display: flex;
            justify-content: space-between;
            align-items: center;
            gap: 8px;
            flex-wrap: wrap;
            margin-bottom: 6px;
        }}

        .df-tl-time {{
            font-size: 0.8rem;
            font-weight: 600;
            color: var(--df-accent);
            font-variant-numeric: tabular-nums;
        }}

        .df-tl-role {{
            font-size: 0.78rem;
            color: var(--df-secondary);
            padding: 2px 7px;
            border: 1px solid var(--df-border);
            border-radius: 14px;
        }}

        .df-tl-place-row {{
            display: flex;
            align-items: center;
            gap: 8px;
            flex-wrap: wrap;
            margin-bottom: 4px;
        }}

        .df-tl-place {{
            font-size: 1.02rem;
            font-weight: 700;
            color: var(--df-text);
            word-break: keep-all;
            overflow-wrap: anywhere;
        }}

        .df-tl-virtual {{
            font-size: 0.72rem;
            color: var(--df-secondary);
            border: 1px solid var(--df-border);
            border-radius: 14px;
            padding: 1px 6px;
            white-space: nowrap;
        }}

        .df-tl-meta {{
            display: flex;
            justify-content: space-between;
            align-items: center;
            gap: 8px;
            flex-wrap: wrap;
            font-size: 0.85rem;
            color: var(--df-secondary);
        }}

        .df-tl-cost {{
            font-weight: 600;
            color: var(--df-text);
            font-variant-numeric: tabular-nums;
        }}

        .df-tl-transfer {{
            position: relative;
            font-size: 0.78rem;
            color: var(--df-secondary);
            padding: 5px 0 8px 6px;
        }}

        .df-tl-transfer::before {{
            content: "";
            position: absolute;
            left: -18px;
            top: 11px;
            width: 5px;
            height: 5px;
            border-radius: 50%;
            background: var(--df-border);
        }}

        /* Budget KPI grid */
        .df-kpi-grid {{
            display: grid;
            grid-template-columns: repeat(2, minmax(0, 1fr));
            gap: 10px;
            margin: 4px 0 6px 0;
        }}

        .df-kpi-card {{
            background: var(--df-card);
            border: 1px solid var(--df-border);
            border-radius: 14px;
            padding: 12px 14px;
        }}

        .df-kpi-label {{
            font-size: 0.76rem;
            color: var(--df-secondary);
            margin-bottom: 4px;
        }}

        .df-kpi-val {{
            font-size: 1.18rem;
            font-weight: 700;
            color: var(--df-text);
            font-variant-numeric: tabular-nums;
            word-break: keep-all;
        }}

        .df-kpi-val.is-accent {{
            color: var(--df-accent);
        }}

        /* Breakdown rows */
        .df-breakdown {{
            background: var(--df-card);
            border: 1px solid var(--df-border);
            border-radius: 14px;
            padding: 12px 14px;
        }}

        .df-bd-row {{
            padding: 7px 0;
            border-bottom: 1px solid var(--df-border);
        }}

        .df-bd-row:last-child {{
            border-bottom: none;
            padding-bottom: 0;
        }}

        .df-bd-top {{
            display: flex;
            justify-content: space-between;
            align-items: center;
            gap: 8px;
            font-size: 0.86rem;
            margin-bottom: 5px;
        }}

        .df-bd-name {{
            display: flex;
            align-items: center;
            gap: 7px;
            color: var(--df-text);
            font-weight: 500;
        }}

        .df-bd-dot {{
            width: 8px;
            height: 8px;
            border-radius: 50%;
            display: inline-block;
            flex-shrink: 0;
        }}

        .df-bd-nums {{
            color: var(--df-secondary);
            font-variant-numeric: tabular-nums;
            white-space: nowrap;
        }}

        .df-bd-track {{
            width: 100%;
            height: 4px;
            background: var(--df-border);
            border-radius: 4px;
            overflow: hidden;
        }}

        .df-bd-fill {{
            height: 100%;
            border-radius: 4px;
        }}

        /* Notice footer */
        .df-footer-notice {{
            background: var(--df-card);
            border: 1px solid var(--df-border);
            border-radius: 14px;
            padding: 14px 16px;
            font-size: 0.82rem;
            color: var(--df-secondary);
            line-height: 1.6;
            word-break: keep-all;
        }}

        .df-footer-notice strong {{
            color: var(--df-text);
        }}

        @media (max-width: 768px) {{
            .block-container {{
                padding-top: 1.35rem;
                padding-left: 0.9rem;
                padding-right: 0.9rem;
            }}
            .df-topbar {{
                gap: 8px;
            }}
            .df-alt-grid {{
                grid-template-columns: repeat(3, minmax(0, 1fr));
                gap: 6px;
            }}
            .df-kpi-grid {{
                grid-template-columns: repeat(2, minmax(0, 1fr));
            }}
            .df-tl-item {{
                padding: 12px;
            }}
        }}

        /* DAYFIT city illustration and itinerary ribbon */
        .df-city-visual, .df-route-panel {{ background:var(--df-card);border:1px solid var(--df-border);border-radius:20px;padding:clamp(14px,2.5vw,24px);margin:8px 0 14px;min-width:0; }}
        .df-map-heading {{ display:flex;align-items:flex-end;justify-content:space-between;gap:10px;flex-wrap:wrap;margin-bottom:16px; }}
        .df-map-kicker {{ font-size:.72rem;letter-spacing:.13em;font-weight:700;color:var(--df-accent); }}
        .df-map-title {{ font-size:clamp(2rem,5vw,3.5rem);font-weight:750;line-height:1.04;letter-spacing:-.055em;color:var(--df-text); }}
        .df-map-title span {{ color:var(--df-accent); }}
        .df-map-sub {{ color:var(--df-secondary);font-size:.91rem; }}
        .df-city-visual svg {{ display:block;width:100%;height:auto;max-height:320px; }}
        .df-map-labels {{ display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:5px;text-align:center;font-size:.82rem;font-weight:600;color:var(--df-text);margin-top:8px; }}
        .df-map-caption {{ font-size:.73rem;line-height:1.5;color:var(--df-secondary);margin-top:12px;overflow-wrap:anywhere; }}
        .df-route-title {{ color:var(--df-text);font-size:clamp(1.08rem,2vw,1.35rem);font-weight:700;margin:4px 0 8px;letter-spacing:-.025em;overflow-wrap:anywhere; }}
        .df-route-grid {{ display:grid;grid-template-columns:repeat(auto-fit,minmax(130px,1fr));gap:12px;margin-top:22px; }}
        .df-route-stop {{ position:relative;background:var(--df-bg);border:1px solid var(--df-border);border-radius:16px;padding:14px 10px 12px;min-width:0;text-align:center; }}
        .df-route-node {{ display:grid;place-items:center;position:absolute;top:-12px;left:calc(50% - 14px);width:28px;height:28px;border:2px solid var(--df-card);border-radius:50%;background:var(--df-accent);color:var(--df-bg);font-size:.72rem;font-weight:800;z-index:1; }}
        .df-route-stop:not(:last-child)::after {{ content:"";position:absolute;top:-1px;left:calc(50% + 14px);width:calc(100% - 16px);border-top:2px dashed var(--df-accent);opacity:.7;pointer-events:none; }}
        .df-route-icon {{ width:clamp(62px,8vw,84px);margin:3px auto 5px; }}
        .df-route-icon svg,.df-route-detail-art svg {{ display:block;width:100%;height:auto; }}
        .df-route-time {{ font-size:.74rem;color:var(--df-accent);font-weight:650;font-variant-numeric:tabular-nums; }}
        .df-route-name {{ font-size:.88rem;font-weight:700;color:var(--df-text);overflow-wrap:anywhere;line-height:1.35;margin:5px 0; }}
        .df-route-area {{ font-size:.78rem;color:var(--df-secondary);overflow-wrap:anywhere; }}
        .df-route-price {{ font-size:.95rem;color:var(--df-text);font-weight:650;margin-top:8px; }}
        .df-map-virtual {{ display:inline-block;font-size:.65rem;font-weight:500;border:1px solid var(--df-border);color:var(--df-secondary);border-radius:8px;padding:0 4px; }}
        .df-route-detail {{ display:flex;align-items:center;gap:18px;background:var(--df-card);border:1px solid var(--df-border);border-radius:16px;padding:15px;margin-bottom:20px; }}
        .df-route-detail-art {{ width:78px;flex-shrink:0;background:var(--iv-ground);border-radius:12px; }}
        .df-route-detail .df-map-caption {{ margin-top:5px; }}
        .df-kpi-val {{ overflow-wrap:anywhere; }}
        .df-alt-grid {{ grid-template-columns:repeat(auto-fit,minmax(74px,1fr)); }}
        .df-bd-top {{ flex-wrap:wrap; }}
        @media (max-width: 768px) {{
            .df-route-grid {{ grid-template-columns:repeat(2,minmax(0,1fr));row-gap:22px; }}
            .df-route-stop::after {{ display:none; }}
            .df-map-labels {{ font-size:.72rem; }}
            div[data-testid="stHorizontalBlock"] {{ flex-wrap:wrap; }}
            div[data-testid="stHorizontalBlock"] > div[data-testid="stColumn"] {{ flex:1 1 100% !important;min-width:0!important;width:100%!important; }}
        }}
        </style>
        """
    )


def build_preferences_query(selected_styles: list[str], free_text: str) -> str:
    """Map selected Travel Style tags and free-text keywords into a deduplicated query string."""
    tokens: list[str] = []
    for style in selected_styles:
        for kw in TRAVEL_STYLE_MAP.get(style, []):
            if kw not in tokens:
                tokens.append(kw)
    for raw in free_text.replace(",", " ").split():
        word = raw.strip()
        if word and word not in tokens:
            tokens.append(word)
    return " ".join(tokens)


def render_header() -> None:
    """Render Minimal Editorial top bar and hero copy."""
    st.html(
        """
        <div class="df-topbar">
            <div class="df-wordmark-wrap">
                <span class="df-wordmark">DAYFIT<span class="df-wordmark-dot">.</span></span>
                <span class="df-slogan">Your budget. Your taste. Your day.</span>
            </div>
            <div class="df-topbar-right">
                <span>TIMELINE · BUDGET PLANNER</span>
                <span class="df-theme-pill">우측 상단 ⋮ 메뉴에서 Light / Dark 전환</span>
            </div>
        </div>
        <div class="df-hero">
            <div class="df-hero-kicker">SEOUL · BUSAN · DAEJEON LOCAL AGENT</div>
            <h1 class="df-hero-title">당신만의 하루를 설계하세요.</h1>
            <p class="df-hero-sub">취향과 예산에 맞는 여행 일정을 추천합니다.</p>
        </div>
        """
    )


def render_section_header(title: str, note: str = "") -> None:
    """Render a refined editorial section divider header."""
    note_html = f'<span class="df-section-note">{html.escape(note)}</span>' if note else ""
    st.html(
        f"""
        <div class="df-section-head">
            <span class="df-section-title">{html.escape(title)}</span>
            {note_html}
        </div>
        """
    )


def format_condition_summary(params: dict) -> str:
    """Return a readable single-line summary of travel conditions."""
    budget = int(params["budget"])
    upper_budget = int(round(budget * 1.07))
    styles = ", ".join(params["styles"]) if params.get("styles") else "스타일 제한 없음"
    extra_kw = params.get("free_preferences", "").strip()
    kw_part = f"{styles} + '{extra_kw}'" if extra_kw else styles
    indoor_part = "실내만" if params.get("indoor_only") else "실내·야외 모두"
    exclude_part = params.get("exclude", "").strip() or "없음"
    return (
        f"{params['city']} · 목표 예산 {budget:,}원(탐색 상한 {upper_budget:,}원) · "
        f"방문 {params['count']}곳 · 최대 {params['hours']}시간 · "
        f"{kw_part} · {indoor_part} · 제외: {exclude_part}"
    )


def _alternative_meta(plan: dict) -> dict[str, str]:
    alt_name = str(plan.get("alternative", ""))
    for prefix, meta in ALTERNATIVE_META.items():
        if alt_name.startswith(prefix):
            return meta
    return {"tag": "OPTION", "label": alt_name or "추천 대안", "desc": "조건에 맞춰 구성된 일정입니다."}


def render_comparison_cards(
    plans: list[dict],
    submitted_budget: int,
    selected_idx: int,
) -> int:
    """Render simultaneous comparison cards for generated alternatives and return selected index."""
    cols = st.columns(len(plans), gap="medium")
    new_selected = selected_idx

    for idx, (col, plan) in enumerate(zip(cols, plans)):
        meta = _alternative_meta(plan)
        is_selected = idx == selected_idx
        diff = int(plan["total_cost"]) - int(submitted_budget)
        if diff > 0:
            delta_text = f"목표 예산 대비 +{diff:,}원 초과"
        elif diff < 0:
            delta_text = f"목표 예산 대비 {abs(diff):,}원 잔여"
        else:
            delta_text = "목표 예산과 동일"

        evidence_count = len(plan.get("evidence", []))
        range_note = "목표 예산 ±7% 범위" if plan.get("target_range") else "예산 근접 유효 조합"
        evidence_note = f" · 문서 근거 {evidence_count}건 반영" if evidence_count else ""

        with col:
            selected_cls = " is-selected" if is_selected else ""
            badge_text = "선택됨" if is_selected else ("±7% 범위" if plan.get("target_range") else "근접 조합")
            st.html(
                f"""
                <div class="df-alt-card{selected_cls}">
                    <div class="df-alt-header">
                        <span class="df-alt-tag">{html.escape(meta['tag'])}</span>
                        <span class="df-alt-badge">{html.escape(badge_text)}</span>
                    </div>
                    <div class="df-alt-title">{html.escape(meta['label'])}</div>
                    <div class="df-alt-cost">{int(plan['total_cost']):,}원</div>
                    <div class="df-alt-delta">{html.escape(delta_text)}</div>
                    <div class="df-alt-grid">
                        <div>
                            <div class="df-alt-stat-label">데모 평점</div>
                            <div class="df-alt-stat-val">{plan['rating']:.2f} / 5.0</div>
                        </div>
                        <div>
                            <div class="df-alt-stat-label">소요 시간</div>
                            <div class="df-alt-stat-val">{plan['total_hours']}시간</div>
                        </div>
                        <div>
                            <div class="df-alt-stat-label">방문 장소</div>
                            <div class="df-alt-stat-val">{len(plan['spots'])}곳</div>
                        </div>
                    </div>
                    <div class="df-alt-desc">{html.escape(meta['desc'])}<br><small>{html.escape(range_note + evidence_note)}</small></div>
                </div>
                """
            )
            btn_label = "현재 선택된 대안" if is_selected else f"{meta['label']} 상세 보기"
            if st.button(
                btn_label,
                key=f"select_plan_{idx}",
                type="primary" if is_selected else "secondary",
                use_container_width=True,
            ):
                new_selected = idx

    return new_selected


def render_comparison_bar_chart(
    plans: list[dict],
    submitted_budget: int,
    selected_idx: int,
) -> None:
    """Render same-axis bar chart comparing plan costs against the target budget rule line."""
    rows = []
    ordered_labels = []
    for idx, plan in enumerate(plans):
        meta = _alternative_meta(plan)
        label = f"{meta['tag']} · {meta['label']}"
        ordered_labels.append(label)
        rows.append(
            {
                "대안": label,
                "예상 총비용": int(plan["total_cost"]),
                "평점": float(plan["rating"]),
                "상태": "선택됨" if idx == selected_idx else "비교 대안",
            }
        )

    if not rows:
        st.info("비교할 대안 비용 데이터가 없습니다.")
        return

    df = pd.DataFrame(rows)
    max_val = max(int(df["예상 총비용"].max()), int(submitted_budget))
    y_max = int(max_val * 1.2) if max_val > 0 else 100000

    st.html(
        f"""
        <div class="df-chart-legend">
            <span class="df-legend-item"><span class="df-legend-swatch" style="background:var(--df-cat-0);"></span>선택된 대안</span>
            <span class="df-legend-item"><span class="df-legend-swatch" style="background:var(--df-cat-1);"></span>비교 대안</span>
            <span class="df-legend-item"><span class="df-legend-dash"></span>목표 예산 기준선 ({int(submitted_budget):,}원)</span>
        </div>
        """
    )

    bars = (
        alt.Chart(df)
        .mark_bar(cornerRadiusTopLeft=4, cornerRadiusTopRight=4, size=44)
        .encode(
            x=alt.X("대안:N", sort=ordered_labels, title=None, axis=alt.Axis(labelAngle=0)),
            y=alt.Y(
                "예상 총비용:Q",
                scale=alt.Scale(domain=[0, y_max]),
                title="예상 총비용 (원)",
                axis=alt.Axis(format=",.0f"),
            ),
            color=alt.Color(
                "상태:N",
                sort=["선택됨", "비교 대안"],
                scale=alt.Scale(domain=["선택됨", "비교 대안"], range=(["#8299FF", "#A3AAB8"] if _initial_theme_mode() == "dark" else ["#294BDB", "#656861"])),
                legend=None,
            ),
            tooltip=[
                alt.Tooltip("대안:N", title="대안"),
                alt.Tooltip("예상 총비용:Q", title="예상 비용(원)", format=",.0f"),
                alt.Tooltip("평점:Q", title="평균 평점", format=".2f"),
            ],
        )
    )

    labels = (
        alt.Chart(df)
        .mark_text(dy=-8, fontSize=12, fontWeight="bold")
        .encode(
            x=alt.X("대안:N", sort=ordered_labels),
            y=alt.Y("예상 총비용:Q"),
            text=alt.Text("예상 총비용:Q", format=",.0f"),
        )
    )

    rule_df = pd.DataFrame([{"기준": "목표 예산", "금액": int(submitted_budget)}])
    rule = (
        alt.Chart(rule_df)
        .mark_rule(strokeDash=[5, 4], strokeWidth=1.8, color="#8299FF" if _initial_theme_mode() == "dark" else "#294BDB")
        .encode(
            y="금액:Q",
            tooltip=[alt.Tooltip("금액:Q", title="목표 예산 기준선(원)", format=",.0f")],
        )
    )

    chart = (bars + labels + rule).properties(width="container", height=250).configure_view(strokeWidth=0)
    st.altair_chart(chart, use_container_width=True, theme="streamlit")


def render_itinerary_timeline(selected_plan: dict) -> None:
    """Render vertical timeline using exact output of tools.build_schedule_table."""
    schedule_df = build_schedule_table([selected_plan])
    if schedule_df.empty:
        st.info("표시할 상세 일정이 없습니다.")
        return

    rows = schedule_df.to_dict("records")
    chunks: list[str] = ['<div class="df-timeline">']

    for idx, row in enumerate(rows):
        time_range = str(row["시간"])
        role = str(row["일정"])
        place = str(row["장소"])
        area = str(row["권역"])
        cost = int(row["예상비용"])
        is_virtual = str(row["데이터"]) == "가상 데이터"
        virtual_badge = '<span class="df-tl-virtual">가상 시연 데이터</span>' if is_virtual else ""

        chunks.append(
            f'<div class="df-tl-item">'
            f'<div class="df-tl-dot"></div>'
            f'<div class="df-tl-top">'
            f'<span class="df-tl-time">{html.escape(time_range)}</span>'
            f'<span class="df-tl-role">{html.escape(role)}</span>'
            f'</div>'
            f'<div class="df-tl-place-row">'
            f'<span class="df-tl-place">{html.escape(place)}</span>'
            f'{virtual_badge}'
            f'</div>'
            f'<div class="df-tl-meta">'
            f'<span>{html.escape(area)}</span>'
            f'<span class="df-tl-cost">{cost:,}원</span>'
            f'</div>'
            f'</div>'
        )

        if idx < len(rows) - 1:
            end_time = time_range.split("–")[-1].strip()
            next_start = str(rows[idx + 1]["시간"]).split("–")[0].strip()
            chunks.append(
                f'<div class="df-tl-transfer">{html.escape(end_time)}–{html.escape(next_start)} · 장소 간 이동 여유 30분</div>'
            )

    chunks.append("</div>")
    st.html("".join(chunks))


def _compute_category_breakdown(selected_plan: dict) -> pd.DataFrame:
    """Group spot costs using the same rules as tools.draw_budget_chart."""
    rows = []
    for spot in selected_plan.get("spots", []):
        category = spot.get("category", "")
        if category == "맛집":
            group = "식사"
        elif category in {"놀거리", "체험"} or _is_activity(spot):
            group = "놀거리·체험"
        elif category == "카페":
            group = "카페·휴식"
        else:
            group = "관광·전시"
        rows.append({"항목": group, "예상비용": int(spot.get("cost", 0))})

    if not rows:
        return pd.DataFrame(columns=["항목", "예상비용", "비중"])

    df = pd.DataFrame(rows).groupby("항목", as_index=False)["예상비용"].sum()
    total = int(df["예상비용"].sum())
    df["비중"] = (df["예상비용"] / total * 100.0) if total > 0 else 0.0
    order_map = {name: idx for idx, name in enumerate(CATEGORY_ORDER)}
    df["_order"] = df["항목"].map(lambda x: order_map.get(x, 99))
    return df.sort_values("_order").drop(columns=["_order"]).reset_index(drop=True)


def render_budget_analysis(selected_plan: dict, submitted_budget: int) -> None:
    """Render budget KPIs, category donut chart, and breakdown rows from actual plan data."""
    total_cost = int(selected_plan.get("total_cost", 0))
    budget_val = int(submitted_budget)
    diff = total_cost - budget_val
    usage_pct = (total_cost / budget_val * 100.0) if budget_val > 0 else 0.0

    diff_label = "초과 금액" if diff > 0 else "남은 예산"
    diff_val = f"+{diff:,}원" if diff > 0 else f"{abs(diff):,}원"

    st.html(
        f"""
        <div class="df-kpi-grid">
            <div class="df-kpi-card">
                <div class="df-kpi-label">총예산</div>
                <div class="df-kpi-val">{budget_val:,}원</div>
            </div>
            <div class="df-kpi-card">
                <div class="df-kpi-label">예상 지출</div>
                <div class="df-kpi-val">{total_cost:,}원</div>
            </div>
            <div class="df-kpi-card">
                <div class="df-kpi-label">{diff_label}</div>
                <div class="df-kpi-val">{diff_val}</div>
            </div>
            <div class="df-kpi-card">
                <div class="df-kpi-label">예산 사용률</div>
                <div class="df-kpi-val is-accent">{usage_pct:.1f}%</div>
            </div>
        </div>
        """
    )

    df = _compute_category_breakdown(selected_plan)
    if df.empty or int(df["예상비용"].sum()) == 0:
        st.info("지출 항목별 금액이 없어 도넛 차트를 표시할 수 없습니다.")
        return

    present_order = df["항목"].tolist()
    palette = (["#8299FF", "#A3AAB8", "#5B77E6", "#586070"] if _initial_theme_mode() == "dark" else ["#294BDB", "#656861", "#5571E3", "#A4A79F"])
    category_palette = [palette[CATEGORY_ORDER.index(cat)] for cat in present_order]
    donut = (
        alt.Chart(df)
        .mark_arc(innerRadius=54, outerRadius=88)
        .encode(
            theta=alt.Theta("예상비용:Q", stack=True),
            color=alt.Color(
                "항목:N",
                sort=present_order,
                scale=alt.Scale(domain=present_order, range=category_palette),
                legend=alt.Legend(orient="bottom", title=None, columns=2),
            ),
            tooltip=[
                alt.Tooltip("항목:N", title="지출 항목"),
                alt.Tooltip("예상비용:Q", title="금액(원)", format=",.0f"),
                alt.Tooltip("비중:Q", title="비중(%)", format=".1f"),
            ],
        )
        .properties(width="container", height=235)
        .configure_view(strokeWidth=0)
    )
    st.altair_chart(donut, use_container_width=True, theme="streamlit")

    breakdown_rows = ['<div class="df-breakdown">']
    for idx, row in enumerate(df.to_dict("records")):
        cat = str(row["항목"])
        cost = int(row["예상비용"])
        share = float(row["비중"])
        cat_var = f"var(--df-cat-{CATEGORY_ORDER.index(cat)})"
        breakdown_rows.append(
            f'<div class="df-bd-row">'
            f'<div class="df-bd-top">'
            f'<span class="df-bd-name"><span class="df-bd-dot" style="background:{cat_var};"></span>{html.escape(cat)}</span>'
            f'<span class="df-bd-nums">{cost:,}원 ({share:.1f}%)</span>'
            f'</div>'
            f'<div class="df-bd-track">'
            f'<div class="df-bd-fill" style="width:{min(100.0, max(0.0, share)):.1f}%; background:{cat_var};"></div>'
            f'</div>'
            f'</div>'
        )
    breakdown_rows.append("</div>")
    st.html("".join(breakdown_rows))


def render_footer_notice() -> None:
    """Render concise required disclaimers about demo prices, virtual spots, and unverified hours."""
    st.html(
        """
        <div class="df-footer-notice">
            <strong>안내 및 유의사항</strong><br>
            • 본 서비스의 가격과 평점은 예산 비교용 데모 추정치이며, 실제 업소·시설이 아닌 <strong>가상 시연 데이터</strong>가 포함되어 있습니다.<br>
            • 실제 입장료, 휴무일, 운영시간 및 실시간 교통·이동시간은 검증하지 않으므로 방문 전 공식 안내를 확인해 주세요.
        </div>
        """
    )
