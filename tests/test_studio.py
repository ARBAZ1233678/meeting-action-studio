import unittest,json,os,threading,urllib.request,urllib.error
from unittest.mock import patch
from pathlib import Path
from http.server import ThreadingHTTPServer
from app.engine import analyze,parse_transcript,attribution,evaluate,validate_llm,InputError,ProviderError,model
from app.training import TRAIN,HOLDOUT
from server import Handler
SAMPLE=(Path(__file__).resolve().parents[1]/"examples/transcript.txt").read_text()
class EngineTests(unittest.TestCase):
    def test_disjoint_holdout(self):
        self.assertTrue(all(t not in {s for v in TRAIN.values() for s in v} for _,t in HOLDOUT))
        self.assertGreater(evaluate()["accuracy"],.7)
    def test_local_model(self):
        r=analyze(SAMPLE);self.assertEqual(r["engine"],"local-ml");self.assertEqual(r["transcript_lines"],12)
        self.assertEqual([len(r[k]) for k in ("summary","actions","decisions","risks","questions")],[3,5,2,2,1])
    def test_exact_evidence_and_pending(self):
        r=analyze(SAMPLE);src={x["id"]:x["text"] for x in r["source"]}
        for k in ("summary","actions","decisions","risks","questions"):
            for row in r[k]:
                self.assertEqual(row["quote"],src[row["source_id"]]);self.assertEqual(row["text"],row["quote"]);self.assertEqual(row["status"],"pending")
    def test_owner_deadline(self):
        r={x["source_id"]:x for x in analyze(SAMPLE)["actions"]}
        self.assertEqual((r["L004"]["owner"],r["L004"]["deadline"]),("Amina","Friday"))
        self.assertEqual(r["L005"]["owner"],"Omar");self.assertIsNone(r["L006"]["owner"]);self.assertIsNone(r["L006"]["deadline"]);self.assertEqual(r["L007"]["deadline"],"2027-01-05");self.assertIsNone(r["L011"]["owner"])
    def test_input_limits(self):
        for t in (""," ",None,42,"a"*40001,"line\n"*301):
            with self.subTest(t=str(t)[:20]),self.assertRaises(InputError):analyze(t)
        with self.assertRaises(InputError):analyze("Hi","bad")
    def test_lines(self):
        r=parse_transcript("\nAmina: I will send notes.\n\nRandom line.\nDecision: Archive file.")
        self.assertEqual([x.id for x in r],["L002","L004","L005"]);self.assertEqual(attribution(r[0]),("Amina",None));self.assertIsNone(r[2].speaker)
    def test_unknown_attribution(self):
        for t in parse_transcript("We need to check this.\nI will send notes.\nAmina: We need to check this."):
            self.assertEqual(attribution(t),(None,None))
    def test_consent(self):
        with patch("app.engine.groq_request") as f:
            with self.assertRaises(InputError):analyze(SAMPLE,"groq",False)
            f.assert_not_called()
    def test_missing_key(self):
        with patch.dict(os.environ,{"GROQ_API_KEY":""}):
            with self.assertRaises(ProviderError):analyze(SAMPLE,"groq",True)
    def test_remote_exact_validation(self):
        t=parse_transcript("Amina: I will send notes by Friday.")
        real={"source_id":"L001","quote":t[0].text,"text":"Fake paraphrase","owner":"Fake"}
        r=validate_llm({"summary":[real],"actions":[real,real,{**real,"quote":"Fake"}],"decisions":[],"risks":[],"questions":[]},t)
        self.assertEqual(r["actions"][0]["text"],t[0].text);self.assertEqual(r["actions"][0]["owner"],"Amina");self.assertEqual(r["discarded_entries"],2)
    def test_invalid_remote(self):
        with self.assertRaises(ProviderError):validate_llm({},parse_transcript("Hi"))
    def test_remote_mock_transport(self):
        q="I will review it by Friday.";row={"source_id":"L001","quote":q,"text":"review"}
        with patch("app.engine.groq_request",return_value={"summary":[row],"actions":[row],"decisions":[],"risks":[],"questions":[]}):
            r=analyze("Jane: "+q,"groq",True);self.assertEqual(r["engine"],"groq-llm");self.assertEqual(r["actions"][0]["owner"],"Jane")
class HTTPTests(unittest.TestCase):
    @classmethod
    def setUpClass(c):
        model();c.server=ThreadingHTTPServer(("127.0.0.1",0),Handler);c.url=f"http://127.0.0.1:{c.server.server_port}";c.thread=threading.Thread(target=c.server.serve_forever,daemon=True);c.thread.start()
    @classmethod
    def tearDownClass(c):c.server.shutdown();c.server.server_close();c.thread.join()
    def request(self,path,body=None,extra=None):
        if body is not None and not isinstance(body,bytes):body=json.dumps(body).encode()
        headers={"Content-Type":"application/json"};headers.update(extra or {})
        try:
            with urllib.request.urlopen(urllib.request.Request(self.url+path,data=body,headers=headers),timeout=10) as r:return r.status,r.headers,r.read()
        except urllib.error.HTTPError as e:return e.code,e.headers,e.read()
    def test_entry_point_and_static(self):
        code,h,b=self.request("/");self.assertEqual(code,200);self.assertIn(b"Meeting Action Studio",b);self.assertEqual(h["Cache-Control"],"no-store");self.assertIn("Content-Security-Policy",h)
        for path in ("/app.js","/styles.css","/api/example","/api/health"):self.assertEqual(self.request(path)[0],200)
        self.assertEqual(self.request("/../server.py")[0],404)
    def test_real_analysis_http(self):
        code,_,body=self.request("/api/analyze",{"transcript":SAMPLE});self.assertEqual(code,200);self.assertEqual(len(json.loads(body)["actions"]),5)
    def test_public_demo_disables_groq(self):
        with patch.dict(os.environ,{"PUBLIC_DEMO":"1","GROQ_API_KEY":"dummy"}):
            self.assertFalse(json.loads(self.request("/api/health")[2])["groq_configured"])
            self.assertEqual(self.request("/api/analyze",{"transcript":"Hi","mode":"groq","consent":True})[0],403)
    def test_validation_http(self):
        for body in ({"transcript":""},b"bad JSON",{"transcript":"x","mode":"groq"}):self.assertEqual(self.request("/api/analyze",body)[0],400)
        self.assertEqual(self.request("/api/analyze",{"transcript":"x"},{"Origin":"https://untrusted.invalid"})[0],403)
        self.assertEqual(self.request("/api/analyze",b"x"*230001)[0],413)
        self.assertEqual(self.request("/api/analyze",b"abc",{"Content-Type":"text/plain"})[0],415)
if __name__=="__main__":unittest.main()
