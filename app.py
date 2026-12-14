import html
import os
import pandas as pd
import streamlit as st

from agent import run_agent
from harness import validate_inputs
from city_visuals import render_city_overview, render_route_overview
from ui_components import (
    DESTINATIONS,
    TRAVEL_STYLES,
    build_preferences_query,
    format_condition_summary,
    inject_editorial_styles,
    render_budget_analysis,
    render_comparison_bar_chart,
    render_comparison_cards,
    render_footer_notice,
    render_header,
    render_itinerary_timeline,
    render_section_header,
)

st.set_page_config(
    page_title="DAYFIT. — Your budget. Your taste. Your day.",
    layout="wide",
    initial_sidebar_state="collapsed",
)


def _init_state() -> None:
    defaults = {
        "city": "서울",
        "travel_styles": [],
        "free_preferences": "",
        "budget": 80000,
        "count": 4,
        "hours": 10,
        "indoor_only": False,
        "exclude": "",
        "ollama_model": os.getenv("OLLAMA_MODEL", ""),
        "allow_over": False,
        "use_llm": False,
        "submitted_params": None,
        "agent_result": None,
        "selected_plan_idx": 0,
        "run_error": None,
    }
    for key, val in defaults.items():
        if key not in st.session_state:
            st.session_state[key] = val


def _select_city(city_name: str) -> None:
    st.session_state["city"] = city_name


def _current_params() -> dict:
    return {
        "city": st.session_state["city"],
        "styles": list(st.session_state["travel_styles"] or []),
        "free_preferences": st.session_state["free_preferences"].strip(),
        "budget": int(st.session_state["budget"]),
        "count": int(st.session_state["count"]),
        "hours": int(st.session_state["hours"]),
        "indoor_only": bool(st.session_state["indoor_only"]),
        "exclude": st.session_state["exclude"].strip(),
        "ollama_model": st.session_state["ollama_model"].strip(),
        "allow_over": st.session_state["allow_over"],
        "use_llm": st.session_state["use_llm"],
    }


def _run_planner(params: dict) -> None:
    preferences_query = build_preferences_query(params["styles"], params["free_preferences"])
    st.session_state["submitted_params"] = dict(params)
    st.session_state["selected_plan_idx"] = 0
    st.session_state["run_error"] = None
    try:
        validate_inputs(params["city"], params["budget"], params["count"])
        with st.spinner("장소 데이터와 문서 근거를 분석해 하루 일정을 설계하고 있습니다..."):
            result = run_agent(
                params["city"],
                int(params["budget"]),
                params["count"],
                preferences_query,
                params["indoor_only"],
                params["exclude"],
                params["hours"],
                os.getenv("OLLAMA_MODEL", ""), params["allow_over"], params["use_llm"],
            )
        st.session_state["agent_result"] = result
    except Exception as exc:
        st.session_state["agent_result"] = None
        st.session_state["run_error"] = "추천 오류. 입력 및 서버 설정을 확인하세요."


_init_state()
inject_editorial_styles()
render_header()
st.info("교육용 가상 데이터 · 실제 여행 정보 아님 · 개인정보를 입력하지 마세요.")

# 1. Destination
render_section_header("01 · DESTINATION", "서울 · 부산 · 대전 중 여행 지역을 선택하세요")
dest_cols = st.columns(3, gap="medium")
for col, dest in zip(dest_cols, DESTINATIONS):
    is_selected = st.session_state["city"] == dest["city"]
    sel_cls = " is-selected" if is_selected else ""
    with col:
        st.html(
            f"""
            <div class="df-dest-card{sel_cls}">
                <div class="df-dest-code">{dest['code']}</div>
                <div class="df-dest-name">{dest['city']}</div>
                <div class="df-dest-sub">{dest['subtitle']}</div>
            </div>
            """
        )
        st.button(
            "선택됨" if is_selected else f"{dest['city']} 선택",
            key=f"dest_btn_{dest['city']}",
            type="primary" if is_selected else "secondary",
            use_container_width=True,
            on_click=_select_city,
            args=(dest["city"],),
        )

render_city_overview(st.session_state["city"])

# 2. Travel Style
render_section_header("02 · TRAVEL STYLE", "원하는 분위기를 복수 선택하거나 키워드를 직접 입력하세요")
with st.container(border=True):
    style_col, kw_col = st.columns([3, 2], gap="large")
    with style_col:
        st.pills(
            "여행 스타일 (복수 선택)",
            options=TRAVEL_STYLES,
            selection_mode="multi",
            key="travel_styles",
        )
        mapped_preview = build_preferences_query(
            st.session_state["travel_styles"] or [],
            st.session_state["free_preferences"],
        )
        if mapped_preview:
            st.caption(f"연결된 탐색 키워드: {mapped_preview}")
        else:
            st.caption("선택하지 않으면 전체 카테고리에서 평점·예산 중심으로 추천합니다.")
    with kw_col:
        st.text_input(
            "추가 선호 키워드",
            key="free_preferences",
            placeholder="예: 바다, 해산물, 과학, 야경",
        )

# 3. Travel Conditions
render_section_header("03 · TRAVEL CONDITIONS", "목표 예산, 방문 장소 수, 체류 시간 한도를 설정하세요")
with st.container(border=True):
    c1, c2, c3 = st.columns([2, 1.3, 1.7], gap="large")
    with c1:
        st.slider(
            "목표 예산 (원)",
            min_value=10000,
            max_value=120000,
            step=5000,
            key="budget",
            format="%d원",
        )
    with c2:
        st.radio(
            "방문 장소 수",
            options=[4, 5, 6],
            format_func=lambda x: f"{x}곳",
            horizontal=True,
            key="count",
        )
    with c3:
        st.slider(
            "일정 시간 한도 (이동 여유 포함)",
            min_value=5,
            max_value=14,
            step=1,
            key="hours",
            format="%d시간",
        )

    c4, c5 = st.columns([1.2, 2.8], gap="large")
    with c4:
        st.checkbox("실내 장소만 선택", key="indoor_only")
    with c5:
        st.text_input(
            "제외 키워드 (쉼표로 구분)",
            key="exclude",
            placeholder="예: 매운 음식, 언덕, 야외",
        )

    st.checkbox("예산 최대 7% 초과 허용",key="allow_over")
    st.checkbox("외부 AI 도구 선택 사용 (도시·예산·시간·선택 태그 및 집계만 전달)",key="use_llm")
    upper_budget = int(st.session_state["budget"] * (1.07 if st.session_state["allow_over"] else 1))
    st.html(
        f"""
        <div class="df-budget-rule-note">
            <strong>예산 탐색 범위 안내</strong> · 선택한 예산 초과 허용 여부를 적용합니다.
            목표 예산 <strong>{int(st.session_state['budget']):,}원</strong> 기준, 탐색 상한은 <strong>{upper_budget:,}원</strong>입니다.
        </div>
        """
    )

current_params = _current_params()
summary_text = format_condition_summary(current_params)
st.html(
    f"""
    <div class="df-summary-strip">
        <div class="df-summary-label">SELECTED CONDITIONS</div>
        <div class="df-summary-text">{html.escape(summary_text)}</div>
    </div>
    """
)

design_clicked = st.button("나의 하루 설계하기", type="primary", use_container_width=True)
st.caption("점심 → 관광 → 놀거리·체험 → 저녁 순서로 최대 3가지 대안을 구성합니다. 가격·평점은 데모용입니다.")

if design_clicked:
    _run_planner(current_params)

# Results area
submitted = st.session_state["submitted_params"]
result = st.session_state["agent_result"]
run_error = st.session_state["run_error"]

if submitted is not None:
    if current_params != submitted:
        prev_summary = format_condition_summary(submitted)
        st.html(
            f"""
            <div class="df-drift-banner">
                <strong>입력 조건이 변경되었습니다.</strong> 현재 화면의 추천 결과는 이전 조건(<em>{html.escape(prev_summary)}</em>) 기준입니다.
                변경한 조건을 반영하려면 <strong>나의 하루 설계하기</strong> 버튼을 다시 눌러 주세요.
            </div>
            """
        )

    if run_error:
        st.error(f"일정 생성 중 오류가 발생했습니다: {run_error}")
    elif result is not None:
        plans = result.get("plans") or []
        submitted_budget = int(submitted["budget"])

        render_section_header(
            "04 · ALTERNATIVE COMPARISON",
            f"{submitted['city']} · 목표 예산 {submitted_budget:,}원 기준 생성된 {len(plans)}개 대안",
        )

        if not plans:
            st.warning(
                "선택한 조건에 맞는 일정을 찾지 못했습니다. 방문 장소 수, 실내 장소만 선택, 또는 제외 키워드를 조정해 보세요."
            )
        else:
            if st.session_state["selected_plan_idx"] >= len(plans):
                st.session_state["selected_plan_idx"] = 0

            new_idx = render_comparison_cards(
                plans,
                submitted_budget,
                st.session_state["selected_plan_idx"],
            )
            if new_idx != st.session_state["selected_plan_idx"]:
                st.session_state["selected_plan_idx"] = new_idx
                st.rerun()

            st.markdown("##### 대안별 예상 비용 비교")
            render_comparison_bar_chart(
                plans,
                submitted_budget,
                st.session_state["selected_plan_idx"],
            )

            selected_plan = plans[st.session_state["selected_plan_idx"]]
            render_section_header(
                "05 · DETAILED PLAN",
                f"선택한 대안: {selected_plan.get('alternative', '')}",
            )

            st.caption("가격·평점은 데모용 추정치입니다. 이동시간은 실제 경로가 아닌 30분 여유 가정이며, 가상 장소가 포함될 수 있습니다.")
            render_route_overview(submitted["city"], selected_plan)
            left_col, right_col = st.columns([6, 4], gap="large")
            with left_col:
                st.markdown("##### ITINERARY")
                render_itinerary_timeline(selected_plan)
            with right_col:
                st.markdown("##### BUDGET ANALYSIS")
                render_budget_analysis(selected_plan, submitted_budget)

# Technical info & Advanced settings (always accessible at bottom)
render_section_header("06 · TECHNICAL DETAILS & SETTINGS", "문서 근거, 실행 기록, 로컬 LLM 설정")

with st.expander("Recommendation Sources — 검색된 문서와 판단 근거", expanded=False):
    if result is None:
        st.caption("일정을 설계하면 검색된 지역 안내 문서와 점수 반영 근거가 이곳에 표시됩니다.")
    else:
        plans = result.get("plans") or []
        if plans:
            sel_idx = min(st.session_state["selected_plan_idx"], len(plans) - 1)
            sel_plan = plans[sel_idx]
            evidences = sel_plan.get("evidence") or []
            st.markdown(f"**선택 대안({sel_plan.get('alternative', '')}) 추천 점수 반영 근거**")
            if evidences:
                for ref in evidences:
                    st.caption(f"• {ref['place']} · {ref['source']} · {ref['page']}쪽")
            else:
                st.caption("선택한 장소명과 직접 일치하는 문서 근거가 없어 데이터 평점과 예산 적합도 중심으로 조합했습니다.")
            st.divider()

        docs = result.get("docs") or []
        st.markdown("**RAG 검색 문서 청크**")
        if docs:
            for item in docs:
                st.markdown(f"**{item['source']} · {item['page']}쪽/위치**")
                st.caption(item["text"])
        else:
            st.caption("검색된 관련 문서 근거가 없습니다.")

with st.expander("Agent Execution Log — 도구 선택 및 실행 기록", expanded=False):
    if result is None:
        st.caption("일정을 설계하면 에이전트의 단계별 도구 호출 및 검증 기록이 이곳에 표시됩니다.")
    else:
        llm_used = bool(result.get("llm_enabled"))
        mode_text = result.get("agent_mode", "로컬 규칙 기반 데모")
        mode_badge = "LLM 실행 포함" if llm_used else "규칙 기반 실행"
        st.markdown(f"**실행 모드 구분:** `{mode_badge}` · {mode_text}")
        if not llm_used and submitted and submitted.get("ollama_model"):
            st.warning(
                "지정한 로컬 Ollama 모델 연결에 실패하여 규칙 기반 경로로 자동 복구했습니다. Ollama 실행 여부와 모델명을 확인하세요."
            )
        log_rows = result.get("log") or []
        if log_rows:
            st.dataframe(pd.DataFrame(log_rows), use_container_width=True, hide_index=True)
        else:
            st.caption("기록된 실행 로그가 없습니다.")

with st.expander("Advanced Settings — 로컬 Ollama 모델 설정", expanded=False):
    st.text_input(
        "로컬 Ollama 모델명 (선택)",
        key="ollama_model",
        placeholder="예: llama3.2, qwen2.5 (비워 두면 규칙 기반 모드로 실행)",
    )
    if result is not None:
        if result.get("llm_enabled"):
            st.success(f"최근 실행 상태: LLM 사용 ({result.get('agent_mode', '')})")
        else:
            st.info(f"최근 실행 상태: 규칙 기반 데모 모드 ({result.get('agent_mode', '')})")
    else:
        st.caption("외부 AI는 서버 환경 변수로 설정하며 선택한 경우에만 제한된 조건을 전달합니다. 이름·학번·연락처를 입력하지 마세요.")

render_footer_notice()
