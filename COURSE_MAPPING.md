# 강좌 내용 활용 매핑표 초안
조원이 실제 코드·시연으로 확인 후 보고서에 넣는다. 원본 자료·실제 LLM·배포 검증은 미완료.
| 학습 내용 | 파일·함수 | 적용 | 확인 |
|---|---|---|---|
| NumPy | tools.py / optimize_itinerary | 조합 비용·평점·시간 배열 계산 | T01,T07 |
| Pandas | tools.py / load_places, filter_spots | CSV 읽기, 잘못된 값 제외, 조건 필터 | T01,T02 |
| 시각화 | tools.py / draw_budget_chart; web/script.js / renderDetail | 항목별 집계·도넛 표시 | T01 수치, 브라우저 시연 필요 |
| RAG | rag.py / make_chunks, build_index, search_travel_docs | 420자 청크, 색인·검색·출처 | T08 가상 원문 3건 |
| 근거 판단 | tools.py / _matched_evidence, optimize_itinerary | 장소명 일치 가산점 | T11 가산점 확인 |
| AI 에이전트 | agent.py / run_agent, allowed_next, _ask_model | 관찰 기반 도구 선택, 실제 연결 또는 복구 | T06 모의 응답만; 실제 LLM 추가 필요 |
| 조건문·함수 | harness.py / check_permission, validate_inputs, verify_plan | 허용 목록·범위·제약 검증 | T02,T04,T05,T10 |
| 리스트·딕셔너리 | agent.py / run_agent | 요청별 상태와 로그 | T03,T06 |
| 신뢰할 수 있는 AI | agent.py / _state_summary; website.py / plan | 데이터 최소화·출력 제한 | T09 |
| 바이브 코딩 | SPEC.md, AGENTS.md | 명세, 개발/검증 규칙 | GitHub 및 프롬프트 원문 |
