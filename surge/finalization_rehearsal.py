"""Three-job historical finalizer rehearsal; never writes GitHub or production SQLite."""
import argparse
from datetime import datetime,timezone
import json
import os
from pathlib import Path
import time
from surge.archive import backup,restore
from surge.collector_handoff import identity,pack,receive,stage_zip,rehearsal
from surge.market import Store,utc
from surge.publication_finalize import receipt,finalize
from surge.shadow_auto_eval import members,api

SEED="48f37cf7c94396d541f2c5fee6d9c5d134a3961c"
SURGE="de6b2bc7e579102dede1b86b69bb171c7961d669"
WORKFLOW=".github/workflows/finalization-rehearsal.yml"
SCOPE="isolated-finalization-rehearsal"

def context():
    event=json.loads(Path(os.environ["GITHUB_EVENT_PATH"]).read_text())
    pr=event["pull_request"]
    rid=event["repository"]["id"]
    if os.environ["GITHUB_EVENT_NAME"]!="pull_request" or pr["head"]["repo"]["id"]!=rid:
        raise ValueError("same-repository PR only")
    repo=os.environ["GITHUB_REPOSITORY"]
    run=int(os.environ["GITHUB_RUN_ID"]); attempt=int(os.environ["GITHUB_RUN_ATTEMPT"])
    return repo,rid,run,attempt,pr["head"]["sha"],pr["head"]["ref"]

def historical_db(path):
    """Use actual historical report rows, not the real production database."""
    rows=json.loads(Path("output/surge_all_scores.json").read_bytes())
    cutoffs={r["as_of_utc"] for r in rows}
    if len(cutoffs)!=1:raise ValueError("mixed cutoffs")
    db=Store(path)
    try:
        db.save_scores(int(utc(next(iter(cutoffs))).timestamp()),rows)
    finally:
        db.close()

def stage(ctx,artifact,label,limit):
    return stage_zip(ctx[0],artifact,*ctx[1:],WORKFLOW,"pull_request",label,limit)

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("mode",choices=("collect","writer","finalize"))
    p.add_argument("--reports",type=int)
    p.add_argument("--history",type=int)
    p.add_argument("--receipt",type=int)
    a=p.parse_args()
    ctx=context()
    expected=identity(ctx[2],ctx[3],SEED)
    if a.mode=="collect":
        pack(Path.cwd(),Path("handoff"),expected)
        historical_db(Path("fixture.sqlite3"))
        backup(Path("fixture.sqlite3"),Path("history-handoff"),SCOPE)
    elif a.mode=="writer":
        data=receive(ctx[0],a.reports,*ctx[1:],SEED,WORKFLOW,"pull_request")
        proof=rehearsal(data,SEED,Path.cwd())
        if proof["status"]!="isolated_writer_verified":raise ValueError("isolated push failed")
        # The real historical remote commit is a read-verification fixture,
        # not the local rehearsal commit and not a new production receipt.
        from surge.report_publish import REPORTS
        from surge.report_source import read
        for path in REPORTS["surge"]:
            if read(ctx[0],SURGE,path)!=data[path]:
                raise ValueError("historical remote report differs from collector payload")
        at=datetime.now(timezone.utc).isoformat()
        item=receipt(expected,"surge",SURGE,at,data)
        Path("writer-receipt").mkdir()
        Path("writer-receipt/receipt.json").write_text(json.dumps(item)+"\n")
    else:
        history=members(stage(ctx,a.history,"history-handoff",64*1024*1024),
                        {"history.sqlite3":64*1024*1024,"manifest.json":65536})
        payload=members(stage(ctx,a.receipt,"writer-receipt",1024*1024),{"receipt.json":65536})
        bundle=Path("restored-bundle");bundle.mkdir()
        for name,data in history.items():(bundle/name).write_bytes(data)
        db=Path("restored.sqlite3")
        restore(bundle,db,SCOPE)
        item=json.loads(payload["receipt.json"])
        if item.get("commit")!=SURGE:raise ValueError("unexpected rehearsal reference")
        now=time.time()
        result=finalize(ctx[0],"main",expected,item,now,db)
        second=finalize(ctx[0],"main",expected,item,now,db)
        store=Store(db)
        try:
            rows=store.db.execute("SELECT as_of,published_at,source,reference FROM publications").fetchall()
            if len(rows)!=1 or rows[0][2:]!=("git_push",SURGE) or not result["archive_recorded"] or second["archive_recorded"]:
                raise ValueError("first publication semantics failed")
            if utc(rows[0][1]).timestamp()!=utc(item["acknowledged_at_utc"]).timestamp():
                raise ValueError("publication time mismatch")
            count=store.db.execute("SELECT COUNT(*) FROM scores WHERE as_of=?",(rows[0][0],)).fetchone()[0]
        finally:store.close()
        if count!=result["gpt_handoff"]["market_count"]:raise ValueError("archive coverage mismatch")
        if result["gpt_handoff"]["source_ref"]!=SURGE:raise ValueError("GPT source mismatch")
        # Rehearsal must never be represented as a production signal or receipt.
        out={"status":"historical_finalizer_verified","archive_market_count":count,
             "duplicate_record_blocked":True,"source_ref":SURGE,
             "gpt_gate_status":result["gpt_handoff"]["status"],"production_write":False,
             "limitations":["Historical public report and newly seeded isolated SQLite fixture.",
                            "Rehearsal acknowledgement time, not original publication time.",
                            "No production database, writer permissions, recovery dispatch or live cutover."]}
        Path("finalization-rehearsal.json").write_text(json.dumps(out,indent=2)+"\n")
        print(json.dumps(out))
if __name__=="__main__":main()
