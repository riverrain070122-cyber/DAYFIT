import json, os, re, urllib.request, time, ssl
from urllib.error import HTTPError, URLError
import certifi
from harness import check_permission, MAX_STEPS, record, validate_inputs, verify_plan
from rag import search_travel_docs
from tools import filter_spots, optimize_itinerary, build_schedule_table, draw_budget_chart
TOOL_STATE_KEYS={"filter_spots":"candidates","search_travel_docs":"docs","optimize_itinerary":"plans","build_schedule_table":"schedule","draw_budget_chart":"chart"}
TOOL_NAMES=list(TOOL_STATE_KEYS)
REASONS={"filter_spots":"입력 조건에 맞는 후보 확인","search_travel_docs":"지역 문서 근거 검색","optimize_itinerary":"후보 및 문서 근거로 조합 평가","build_schedule_table":"방문 순서와 시간표 구성","draw_budget_chart":"지출 항목 집계"}
TAGS=("자연","바다","산책","전시","문화","맛집","카페","체험","쇼핑","휴식","과학")

def choose_next_tool(state, completed=None):
    if "candidates" in state and state["candidates"].empty: return None
    if "plans" in state and not state["plans"]: return None
    return next((t for t,k in TOOL_STATE_KEYS.items() if k not in state),None)

def allowed_next(state):
    if "candidates" in state and state["candidates"].empty: return ["finish"]
    if "plans" in state and not state["plans"]: return ["finish"]
    options=[]
    for t,k in TOOL_STATE_KEYS.items():
        if k in state: continue
        if t=="optimize_itinerary" and not {"candidates","docs"}<=state.keys(): continue
        if t in ("build_schedule_table","draw_budget_chart") and "plans" not in state: continue
        options.append(t)
    return options or ["finish"]

def _state_summary(state):
    a=state["input"]
    # No arbitrary text, place names, documents, user ID, or keys transmitted to external LLM.
    summary={"city":a["city"],"budget":a["budget"],"count":a["count"],"hours":a["max_hours"],"indoor":a["indoor_only"],"allow_over":a["allow_over"],"selected_tags":[t for t in TAGS if t in a["preferences"].split()],"has_exclusion":bool(a["exclude"]),"completed":[k for k in TOOL_STATE_KEYS.values() if k in state],"last_observation":state.get("last_observation","")}
    if "candidates" in state: summary["candidate_count"]=len(state["candidates"])
    if "docs" in state: summary["document_count"]=len(state["docs"])
    if "plans" in state: summary["plan_count"]=len(state["plans"])
    return summary

def _ask_model(provider,model,state,timeout=20):
    prompt="읽기 전용 여행 에이전트입니다. 관찰과 목표에 따라 다음 도구 하나를 선택하세요. 후보가 없으면 finish. 가능한 도구 중 선택하고 JSON {\"tool\":\"도구명\"}만 반환하세요. 계산하지 마세요. 도구 목록: "+json.dumps(allowed_next(state),ensure_ascii=False)+"\n관찰: "+json.dumps(_state_summary(state),ensure_ascii=False)
    if provider=="Gemini":
        if not re.fullmatch(r"[A-Za-z0-9._-]+",model): raise ValueError("모델 설정 오류")
        url="https://generativelanguage.googleapis.com/v1beta/models/"+model+":generateContent"
        headers={"Content-Type":"application/json","x-goog-api-key":os.environ["GEMINI_API_KEY"]}
        payload={"contents":[{"parts":[{"text":prompt}]}],"generationConfig":{"temperature":0,"responseMimeType":"application/json"}}
    else:
        url="http://127.0.0.1:11434/api/chat";headers={"Content-Type":"application/json"}
        payload={"model":model,"messages":[{"role":"user","content":prompt}],"stream":False,"format":"json","options":{"temperature":0}}
    request=urllib.request.Request(url,data=json.dumps(payload).encode(),headers=headers,method="POST")
    context = ssl.create_default_context(cafile=certifi.where()) if provider == "Gemini" else None
    with urllib.request.urlopen(request,timeout=timeout,context=context) as res: body=json.loads(res.read())
    content=body["candidates"][0]["content"]["parts"][0]["text"] if provider=="Gemini" else body["message"]["content"]
    return json.loads(content).get("tool")

def _safe_error(exc):
    # Fixed labels only; never serialize exception text, request URLs, keys or model responses.
    if isinstance(exc, HTTPError):
        return {400:"HTTP 400 · 인증 또는 요청 형식 확인",401:"HTTP 401 · 인증 확인",403:"HTTP 403 · 접근 권한 확인",404:"HTTP 404 · 모델 설정 확인",429:"HTTP 429 · 사용 한도 확인",503:"HTTP 503 · 서비스 일시 오류"}.get(exc.code,"HTTP 요청 오류")
    reason = exc.reason if isinstance(exc, URLError) else exc
    if isinstance(reason, ssl.SSLCertVerificationError): return "SSL 인증서 검증 실패"
    if isinstance(reason, TimeoutError): return "응답 시간 초과"
    if isinstance(exc, URLError): return "네트워크 연결 오류"
    if isinstance(exc, (ValueError, KeyError, IndexError, TypeError)): return "응답 형식 오류"
    return "연결 오류 · 상세 정보 비공개"

def _execute(tool,state):
    a=state["input"]
    if tool=="filter_spots":
        state["candidates"]=filter_spots(a["city"],a["budget"],a["preferences"],a["indoor_only"],a["exclude"]); return f'{len(state["candidates"])}개 후보'
    if tool=="search_travel_docs":
        state["docs"]=search_travel_docs(a["city"]+" 관광 명소 운영 안내 "+a["preferences"]);return f'{len(state["docs"])}개 근거 청크'
    if tool=="optimize_itinerary":
        plans=optimize_itinerary(state["candidates"],a["budget"],a["count"],a["max_hours"],state["docs"],a["allow_over"])
        for p in plans:p["checks"]=verify_plan(p,a)
        state["plans"]=[p for p in plans if all(p["checks"].values())];return f'{len(state["plans"])}개 조건 검증 대안'
    if tool=="build_schedule_table":state["schedule"]=build_schedule_table(state["plans"]);return f'{len(state["schedule"])}개 시간표 행'
    if tool=="draw_budget_chart":state["chart"]=draw_budget_chart(state["plans"],a["budget"]);return "지출 항목 집계 완료"
    raise ValueError("미허용 도구")

def run_agent(city,budget,count,preferences="",indoor_only=False,exclude="",max_hours=9,ollama_model="",allow_over=False,use_llm=False):
    validate_inputs(city,budget,count,max_hours)
    state={"input":dict(city=city,budget=budget,count=count,preferences=preferences,indoor_only=indoor_only,exclude=exclude,max_hours=max_hours,allow_over=allow_over)}
    provider="Gemini" if use_llm and os.getenv("GEMINI_API_KEY") and os.getenv("GEMINI_MODEL") else "Ollama" if ollama_model and not os.getenv("VERCEL") else ""
    model=os.getenv("GEMINI_MODEL","") if provider=="Gemini" else ollama_model
    log=[]; llm_steps=0; rule_steps=0; active=bool(provider); failure=False; started=time.monotonic()
    if use_llm and not provider: failure=True;record(log,0,"외부 AI 연결 설정 없음","실행 모드","규칙 기반으로 실행")
    for step in range(1,MAX_STEPS+1):
        options=allowed_next(state)
        if options==["finish"]: break
        tool=None; source="규칙"
        if active:
            try:
                remaining=100-(time.monotonic()-started)
                if remaining<=1: raise TimeoutError()
                tool=_ask_model(provider,model,state,timeout=min(20,remaining));source="LLM"
            except Exception as exc:
                active=False;failure=True;record(log,step,"LLM 연결 또는 응답 오류","복구",_safe_error(exc)+" · 규칙 기반 전환");continue
            if not check_permission(tool) or tool not in options:
                record(log,step,"허용 목록 또는 실행 전제조건 검사","미허용 호출","차단됨");state["last_observation"]="도구 호출 차단";active=False;failure=True;continue
        else:tool=choose_next_tool(state)
        if tool is None:break
        if not check_permission(tool) or tool not in options:
            record(log,step,"실행 전 검사","미허용 호출","차단됨");break
        try:
            obs=_execute(tool,state)
            if source=="LLM":llm_steps+=1
            else:rule_steps+=1
            record(log,step,source+" · "+REASONS[tool],tool,obs);state["last_observation"]=obs
        except Exception:
            failure=True;record(log,step,"도구 실행 오류",tool,"오류 발생; 세부정보 비공개");break
    complete=allowed_next(state)==["finish"]
    if not complete:record(log,MAX_STEPS,"실행 종료","단계 한도 또는 오류","완료되지 않은 결과는 제공하지 않음")
    mode=(provider+" LLM" if llm_steps and not rule_steps and not failure else "혼합 모드 (LLM + 규칙)" if llm_steps else "규칙 기반 (LLM 미실행)")
    return dict(candidates=state.get("candidates"),plans=state.get("plans",[]) if complete else [],docs=state.get("docs",[]),schedule=state.get("schedule"),chart=state.get("chart"),log=log,llm_enabled=bool(llm_steps),agent_mode=mode,complete=complete,failed=failure)
