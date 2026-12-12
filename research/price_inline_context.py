"""Join the same-run local snapshot without waiting for another workflow."""
import argparse
import hashlib
import json
from pathlib import Path
import time
from research import live_price as lp
from research.price_model_context import fuse
from surge.gpt_handoff import build

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--snapshot",type=Path,required=True)
    p.add_argument("--report",type=Path,required=True)
    p.add_argument("--ref",required=True)
    p.add_argument("--output",type=Path,required=True)
    a=p.parse_args()
    s=json.loads(a.snapshot.read_text())
    raw=a.report.read_bytes()
    now=time.time()
    model=build(json.loads(raw),now,a.ref,hashlib.sha256(raw).hexdigest())
    sources=[("same_run_upbit",s,None)] if s.get("coverage_status")=="complete" and s.get("halted") is None else []
    out=fuse(model,sources,now,["KRW-MPLX"])
    out["source_snapshot_sha256"]=hashlib.sha256(a.snapshot.read_bytes()).hexdigest()
    out["limitations"].append("Same-run local diagnostic; authenticate raw snapshot and recheck freshness before reuse.")
    lp.write(a.output,out)
    print("INLINE_CONTEXT "+json.dumps(out,allow_nan=False),flush=True)
if __name__=="__main__":main()
