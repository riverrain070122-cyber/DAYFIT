"""DAYFIT local server and shared API implementation. No user request persistence."""
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
import json, mimetypes, math, os
from urllib.parse import urlsplit, unquote
ROOT=Path(__file__).resolve().parent
WEB=ROOT/'web'

def safe(v):
    if isinstance(v,dict): return {str(k):safe(x) for k,x in v.items()}
    if isinstance(v,(list,tuple)): return [safe(x) for x in v]
    if hasattr(v,'item'):
        try: return safe(v.item())
        except Exception: pass
    if isinstance(v,float) and not math.isfinite(v): return None
    if v is None or isinstance(v,(str,int,float,bool)): return v
    return None

def plan(p):
    from harness import validate_inputs
    from agent import run_agent
    from tools import build_schedule_table
    if not isinstance(p,dict): raise ValueError('입력 형식을 확인해 주세요.')
    city,budget,count,hours=(p.get(k) for k in ('city','budget','count','max_hours'))
    validate_inputs(city,budget,count,hours)
    def text(k,limit):
        v=p.get(k,'')
        if not isinstance(v,str) or len(v)>limit: raise ValueError('입력 길이 또는 형식을 확인해 주세요.')
        return v.strip()
    def flag(k):
        v=p.get(k,False)
        if type(v) is not bool:raise ValueError('선택 조건 형식을 확인해 주세요.')
        return v
    r=run_agent(city,budget,count,text('preferences',300),flag('indoor_only'),text('exclude',200),hours,
                os.getenv('OLLAMA_MODEL','') if not os.getenv('VERCEL') else '',flag('allow_over'),flag('use_llm'))
    plans=[]
    for item in r['plans']:
        # Allowlist response fields. Do not expose arbitrary CSV columns or raw internal state.
        obj={k:item[k] for k in ('alternative','total_cost','rating','total_hours','checks','evidence')}
        obj['spots']=[{k:s[k] for k in ('category','cost','tags')} for s in item['spots']]
        obj['schedule']=build_schedule_table([item]).to_dict('records');plans.append(obj)
    return safe({'plans':plans,'docs':r['docs'],'log':r['log'],'agent_mode':r['agent_mode'],'complete':r['complete'], 'data_warning':'교육용 가상 장소·가격·평점 및 자체 작성 문서입니다. 실제 여행 정보를 제공하지 않습니다. AI 추천은 오류가 있을 수 있습니다.'})

class APIHandler(BaseHTTPRequestHandler):
    def log_message(self,*args): pass
    def send_json(self,obj,status=200):
        data=json.dumps(obj,ensure_ascii=False,allow_nan=False).encode()
        self.send_response(status);self.send_header('Content-Type','application/json; charset=utf-8');self.send_header('Cache-Control','no-store, private');self.send_header('X-Content-Type-Options','nosniff');self.send_header('Content-Length',str(len(data)));self.end_headers();self.wfile.write(data)
    def do_POST(self):
        if urlsplit(self.path).path!='/api/plan':return self.send_json({'error':'요청 주소 오류'},404)
        origin=self.headers.get('Origin');host=self.headers.get('Host','')
        if origin and (urlsplit(origin).netloc!=host or urlsplit(origin).scheme not in ('http','https')):return self.send_json({'error':'허용되지 않은 요청 출처입니다.'},403)
        if self.headers.get('Content-Type','').split(';')[0]!='application/json':return self.send_json({'error':'JSON 요청만 허용합니다.'},415)
        try:
            size=int(self.headers.get('Content-Length','0'))
            if not 0<size<=4096:raise ValueError('입력 크기를 확인해 주세요.')
            payload=json.loads(self.rfile.read(size));self.send_json(plan(payload))
        except (ValueError,TypeError):self.send_json({'error':'도시, 예산, 장소 수, 여행 시간 또는 입력 형식을 확인해 주세요.'},400)
        except Exception:self.send_json({'error':'추천 서버 오류입니다. 관리자에게 문의해 주세요.'},500)
    def do_GET(self):self.send_json({'error':'POST 요청을 사용해 주세요.'},405)

class Handler(APIHandler):
    def do_GET(self):
        path=unquote(urlsplit(self.path).path)
        if path=='/api/status':return self.send_json({'data':(ROOT/'data'/'places.csv').is_file(),'llm_configured':bool(os.getenv('GEMINI_API_KEY') and os.getenv('GEMINI_MODEL'))})
        f=(WEB/('index.html' if path=='/' else path.lstrip('/'))).resolve()
        if not f.is_relative_to(WEB) or not f.is_file():return self.send_json({'error':'파일 없음'},404)
        raw=f.read_bytes();mime=mimetypes.guess_type(f.name)[0] or 'application/octet-stream'
        self.send_response(200);self.send_header('Content-Type',mime);self.send_header('X-Content-Type-Options','nosniff');self.send_header('Referrer-Policy','no-referrer');self.send_header('Content-Length',str(len(raw)));self.end_headers();self.wfile.write(raw)
if __name__=='__main__':
    print('DAYFIT 홈페이지: http://localhost:8510',flush=True)
    ThreadingHTTPServer(('127.0.0.1',8510),Handler).serve_forever()
