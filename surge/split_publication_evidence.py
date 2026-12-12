"""Candidate split-job evidence contract; legacy readers remain unchanged."""
from surge.market import utc

JOBS=("collect-readonly","publish-reports","finalize-history")
STEPS=("Collect and score Surge","Publish fresh Surge report","Finalize verified Surge receipt")

def evidence(report,jobs,run,now):
    """Fail closed on missing, ambiguous or failed split-job evidence.

    Requires trusted same-attempt job metadata and separately verified receipt.
    Does not authenticate a commit or permit a recovery dispatch by itself.
    """
    try:
        if run["status"]!="completed" or run["conclusion"]!="success":
            return "run_not_successful"
        times=[]
        for name,step in zip(JOBS,STEPS):
            group=[j for j in jobs if j["name"]==name]
            if len(group)!=1 or group[0].get("conclusion")!="success":
                return "job_not_confirmed:"+name
            ss=[s for s in group[0].get("steps",[]) if s["name"]==step]
            if len(ss)!=1 or ss[0].get("conclusion")!="success":
                return "step_not_confirmed:"+step
            times.append(tuple(utc(ss[0][k]).timestamp() for k in ("started_at","completed_at")))
        available=utc(report["available_at_utc"]).timestamp()
        begin=utc(run["run_started_at"]).timestamp()
        end=utc(run["updated_at"]).timestamp()
        if not begin<=times[0][0]<=available<=times[0][1]<=times[1][0]<=times[1][1]<=times[2][0]<=times[2][1]<=end<=now:
            return "publication_chronology_invalid"
        return "split_steps_confirmed"
    except (KeyError,ValueError,TypeError,AttributeError,OverflowError):
        return "invalid_evidence"
