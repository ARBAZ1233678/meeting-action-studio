import argparse,json,os
from http.server import ThreadingHTTPServer,BaseHTTPRequestHandler
from pathlib import Path
from urllib.parse import urlparse
from app.engine import analyze,evaluate,model,InputError,ProviderError
ROOT=Path(__file__).parent
ASSETS={"/":("index.html","text/html"),"/app.js":("app.js","text/javascript"),"/styles.css":("styles.css","text/css")}
class Handler(BaseHTTPRequestHandler):
    def send(self,status,data,kind):
        self.send_response(status);self.send_header("Content-Type",kind+"; charset=utf-8");self.send_header("Content-Length",str(len(data)))
        for k,v in {"Cache-Control":"no-store","X-Content-Type-Options":"nosniff","Referrer-Policy":"no-referrer","X-Frame-Options":"DENY","Content-Security-Policy":"default-src 'self'; script-src 'self'; style-src 'self'; img-src 'self' data:; connect-src 'self'; object-src 'none'; base-uri 'none'; frame-ancestors 'none'"}.items():self.send_header(k,v)
        self.end_headers()
        try:self.wfile.write(data)
        except (BrokenPipeError,ConnectionResetError):pass
    def j(self,status,obj):self.send(status,json.dumps(obj,ensure_ascii=False).encode(),"application/json")
    def do_GET(self):
        path=urlparse(self.path).path
        if path in ASSETS:
            name,mime=ASSETS[path];self.send(200,(ROOT/"static"/name).read_bytes(),mime)
        elif path=="/api/health": self.j(200,{"status":"ok","local_ml":True,"groq_configured":bool(os.getenv("GROQ_API_KEY")) and os.getenv("PUBLIC_DEMO")!="1","schema_version":"1.0"})
        elif path=="/api/example":self.j(200,{"transcript":(ROOT/"examples/transcript.txt").read_text()})
        else:self.j(404,{"error":"Not found"})
    def do_POST(self):
        if urlparse(self.path).path!="/api/analyze":self.j(404,{"error":"Not found"});return
        try:
            origin=self.headers.get("Origin")
            if origin and urlparse(origin).netloc!=self.headers.get("Host"):self.j(403,{"error":"Cross-origin requests rejected."});return
            if not self.headers.get("Content-Type","").lower().startswith("application/json"):self.j(415,{"error":"Expected application/json."});return
            length=int(self.headers.get("Content-Length",0))
            if length<=0 or length>230000:self.j(413,{"error":"Invalid request size."});return
            data=json.loads(self.rfile.read(length))
            if not isinstance(data,dict):raise InputError("Expected JSON object.")
            if os.getenv("PUBLIC_DEMO")=="1" and data.get("mode")=="groq":self.j(403,{"error":"External AI is disabled on the public demo."});return
            self.j(200,analyze(data.get("transcript"),data.get("mode","local"),data.get("consent",False)))
        except InputError as e:self.j(400,{"error":str(e)})
        except (ValueError,UnicodeDecodeError):self.j(400,{"error":"Invalid request JSON."})
        except ProviderError as e:self.j(502,{"error":str(e)})
        except Exception:self.j(500,{"error":"Analysis failed. Retry with a shorter transcript."})
def main():
    p=argparse.ArgumentParser();p.add_argument("--host",default=os.getenv("HOST","127.0.0.1"));p.add_argument("--port",type=int,default=int(os.getenv("PORT","8000")));p.add_argument("--evaluate",action="store_true");a=p.parse_args()
    if a.evaluate:print(json.dumps(evaluate(),indent=2));return
    model();s=ThreadingHTTPServer((a.host,a.port),Handler);print(f"Meeting Action Studio ready at http://{a.host}:{a.port}",flush=True)
    try:s.serve_forever()
    except KeyboardInterrupt:pass
    finally:s.server_close()
if __name__=="__main__":main()
