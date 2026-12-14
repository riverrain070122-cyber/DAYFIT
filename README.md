# DAYFIT V5 — 나에게 맞는 하루
서울·부산·대전의 예산·취향·시간 조건에 따른 교육용 여행 계획 및 비교 에이전트. 2026 인공지능 개론 프로젝트. 이 패키지는 기존 V4 디자인을 보존한 공개용 개발본이며, 팀 원본 314행 및 원본 문서 6개는 포함하지 않는다. 대신 개인정보 없는 자체 작성 가상 장소 51개와 도시별 가상 안내문 3개를 포함한다. 실제 업체, 가격, 영업 정보가 아니다.

## 로컬 실행
Python 3.11~3.12 권장. Windows `01_INSTALL_WINDOWS.bat` → `02_RUN_WINDOWS.bat`. Mac은 홈 폴더에 압축을 풀고 `bash 01_install_mac.sh` → `bash 02_run_mac.sh`. 브라우저 http://localhost:8510. `PREVIEW.html`은 설치 없이 작동하는 화면 예시이며 실제 엔진을 사용하지 않는다.

목표 예시: 부산 8만원 4곳 바다 / 서울 10만원 6곳 실내, 공방 제외 / 대전 5만원 4곳 문화. `python -m unittest discover -s tests -v`로 가상 자료 기준 자동 검증.

## 실제 LLM 모드
서버 환경 변수 `GEMINI_API_KEY`, `GEMINI_MODEL`을 운영자가 설정하고 앱에서 외부 AI 사용을 선택하면 Gemini가 현재 관찰에 따라 도구를 선택한다. 모델 ID는 AI Studio에서 현재 제공되는 호환 모델을 확인하여 설정한다. 키가 없거나 실패하면 규칙 기반 또는 혼합 모드로 명시한다. 실제 API 및 배포는 팀이 확인해야 한다. 자유 입력 및 문서 원문은 외부 LLM에 전송하지 않으며, 구조화 조건과 집계만 전송한다. 제공사 정책 및 무료 한도 확인 필수. 공개 앱에서는 API 사용량 남용 방지를 위해 운영자 한도 및 외부 AI 사용 제한을 설정한다.

## 공개 및 제출
Vercel용 `api/plan.py`, `vercel.json`을 제공한다. GitHub 공개 전 `PRIVACY_CHECKLIST.md`를 확인하고 Vercel에서 저장소 연결 후 Framework Preset Other, output `web`, 환경 변수 등록. 실제 배포 주소는 아직 없음. README에 실제 앱 주소와 조 번호(학번·실명 제외)를 팀이 추가한다. Streamlit은 기존 디자인 보존용 보조 버전이며 `pip install -r requirements-streamlit.txt` 후 `streamlit run app.py`로 실행할 수 있으나 V5에서 실제 Streamlit 런타임은 검증하지 않았다.

## 데이터 출처 및 권리
`data/places.csv` 51행: DAYFIT 교육용으로 새로 만든 가상 데이터. `docs/*_가상여행_설계규칙.txt` 3개: DAYFIT용 자체 작성 가상 안내문. `web/assets/*.webp`: ChatGPT로 생성한 도시 콘셉트 풍경. AI 생성 이미지의 권리/정책은 공개 전 확인한다. 팀의 기존 원본 데이터로 교체하는 경우 개인정보와 재배포 권한 검토, 출처 기록 및 전체 테스트를 다시 수행한다. 실제 자료를 가상 자료라고 혼동시키지 말고 데이터 안내 문구도 갱신한다.
