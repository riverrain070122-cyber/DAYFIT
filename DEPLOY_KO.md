# Vercel 배포 준비 (실제 배포는 아직 하지 않음)
1. 이 폴더를 새 GitHub 공개 저장소에 올리기 전 PRIVACY_CHECKLIST.md 점검. V5 가상 데이터만 기본 제공. .gitignore 확인. 개인 보고서, 원본 수업 자료, 비밀 키 제외.
2. Vercel에서 Add New Project → 해당 저장소 Import → Framework Preset Other, Root Directory는 이 폴더, Output Directory web. `vercel.json`에 정적 출력과 Python API 설정이 들어 있다. Python 함수 `/api/plan`이 실제 계산을 담당한다.
3. Google AI Studio에서 무료 사용 가능 조건과 모델 ID 확인. Vercel 프로젝트 Environment Variables에 GEMINI_API_KEY, GEMINI_MODEL 등록. 키를 코드·프런트엔드·대화에 적지 말 것. 유료 전환/추가 과금은 운영자가 직접 확인.
4. 배포 후 화면의 외부 AI 사용을 체크하고 추천. 실제 로그의 LLM 선택 순서 및 결과를 확인. 연결 실패 시 규칙 기반 표시는 정상적인 복구이나 실제 LLM 필수 조건을 충족한 증거는 아니다.
5. 시크릿 창/모바일에서 검증, 정상 추천 및 실패 조건 실행. README에 앱 주소와 조 번호 기재. 실제 GitHub 주소와 앱 주소를 LMS에 제출.
6. 오류 시 빌드 로그에서 민감정보를 제외하고 확인. Vercel 설정/번들 크기/모델 제공 여부는 실제 배포 시 달라질 수 있다. 대안: 기존 Streamlit 앱을 별도로 배포하되 requirements-streamlit.txt를 requirements.txt에 병합하고 환경 변수/Secrets를 서버에서 읽도록 설정 및 검증. 이번 ZIP은 Vercel 우선이며 Streamlit 실행은 미검증.

공식 문서: https://vercel.com/docs/functions/runtimes/python / https://vercel.com/docs/project-configuration/vercel-json / https://ai.google.dev/gemini-api/docs
