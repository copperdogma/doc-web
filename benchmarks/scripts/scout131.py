"""Scout 131 native admission, protected dispatch and maintained scorers."""
import sys
from pathlib import Path
from benchmarks.scripts import scout119_doc_web as g, scout128_doc_web as m
from benchmarks.scripts import scout124_docweb as previous
from modules.common.table_source_review import source_request
g.NEON = "gemini-helium"
g.RATES[g.NEON] = g.RATES[g.HYDROGEN]
g.RATES[m.FLASH] = (750,38,3750)
g.E = g.ROOT/"docs/evals/evidence/108-helium"
g.RAW = g.ROOT/"output/fixtures/scout131"
g.CAPS = {"ocr":4500000000, "table":1500000000, "crop":3000000000}
g.CANDIDATE_MAX = {"ocr":5, "table":5, "crop":3}
parser=g.parse
def parse(model,body,data):
    if model==m.FLASH:
        return previous.validate_google(model,data,body)
    return parser(model,body,data)
g.parse=parse

def freeze():
    from tools import neon_detector_099_runtime as rt
    g.E.mkdir(parents=True)
    g.RAW.mkdir(parents=True,mode=0o700)
    rows={}
    def put(name,lane,model,body,case):
        raw=g.wire(body)
        p=g.RAW/(name+".request.json")
        g.secure(p,raw)
        rows[name]=dict(lane=lane,model=model,case=case,request=str(p.relative_to(g.ROOT)),sha256=g.digest(raw),
            reserve_nanousd=270000000 if model==m.FLASH else g.slot_reserve(model,body))
    for case in ["barney","alverson"]:
        for model in [g.NEON,g.HYDROGEN,m.FLASH]:
            b=g.load(g.OLD/f"ocr-{case}-{'control' if model==m.FLASH else 'candidate'}.json")
            put(case+"-"+model,"ocr",model,b,case)
            if case=="barney" and model==g.NEON:
                b["generationConfig"]["thinkingConfig"]["thinkingLevel"]="XHIGH"
                put("barney-xhigh","ocr",model,b,case)
    for case in ["image-positive","ambiguity-negative","native-positive"]:
        s=source_request(m.PUBLIC/case/"page.png")
        b=g.load(g.OLD/f"table-{case}-candidate.json")
        assert b['systemInstruction']['parts'][0]['text']==s['input'][0]['content'][0]['text']
        assert b['contents'][0]['parts'][1]['inlineData']['data']==s['input'][1]['content'][1]['image_url'].split(',')[1]
        b["generationConfig"]["responseJsonSchema"]=s['text']['format']['schema']
        b["generationConfig"]["thinkingConfig"]["thinkingLevel"]="LOW"
        put(case,"table",g.NEON,b,case)
    for row in rt.capture_matrix():
        b=g.load_bytes(row['body_bytes'])
        if row["role"]=="caption":
            b["generationConfig"]["maxOutputTokens"]=8192
        put(row["slot"],"crop",g.NEON if row["arm"]=="candidate" else g.FLASH,b,row["page"])
    files=[Path(__file__),Path(g.__file__),Path(m.__file__),g.ROOT/"tools/neon_detector_099_runtime.py"]
    g.save(g.E/"matrix.json",dict(cases=rows,caps=g.CAPS,control_sol_cap=2000000000,judge=None,concurrency=1,
        producer_sha256={str(f.relative_to(g.ROOT)):g.digest(f.read_bytes()) for f in files}))
    g.save(g.E/"ledger.json",dict(closed=False,calls=[]))

if __name__=="__main__":
    if sys.argv[1]=="freeze":
        freeze()
    elif sys.argv[1]=="run":
        slot=sys.argv[2]
        a=g.load(g.E/"admission.json")[slot]
        row,_,_=g.body_for(slot)
        if row["lane"]=="table" or row["model"]==m.FLASH:
            assert 0<a["count"]<=26000
        r=g.send(slot,recover="recover" in sys.argv)
        print(r,flush=True)
        if r['confidence']=="eligible" and row['lane']!="crop":
            if row["lane"]=="table":
                assert a["count"]==r["usage"]["promptTokenCount"]
            score=m.semantic_score(row,(g.RAW/(r['attempt']+'.answer.txt')).read_text())
            g.save(g.E/(r["attempt"]+".score.json"),score)
            print(score)
    elif sys.argv[1]=="admit":
        g.admit()
