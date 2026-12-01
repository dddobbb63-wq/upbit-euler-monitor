"""Read-only operational health report. Does not generate or change trade signals."""
import argparse,json,os,time
from datetime import datetime,timezone
from pathlib import Path
from urllib.request import Request,urlopen
from urllib.error import HTTPError

UTC=timezone.utc
FRESH_MIN=90
CRITICAL_MIN=180
RUN_TIMEOUT_MIN=45
WORKFLOWS={'upbit':'collect.yml','cross':'cross-market.yml'}

def stamp(s):
    d=datetime.fromisoformat(s.replace('Z','+00:00'))
    if d.tzinfo is None: raise ValueError('timezone required')
    return d.timestamp()

def minutes(now,t): return round((now-t)/60,2)
def issue(code,severity,detail): return dict(code=code,severity=severity,detail=detail)
def count(r,k):
    n=r[k]
    if type(n) is not int or n<0: raise ValueError('invalid count '+k)
    return n

def assess_report(r,kind,now):
    issues=[]; info={}
    if not isinstance(r,dict):
        return {},[issue(kind+'_missing','critical','Report missing or unreadable')]
    try:
        if kind=='legacy' and r.get('mode')!='live_api': raise ValueError('wrong data mode')
        if kind=='surge' and r.get('schema_version')!='2.1': raise ValueError('unsupported schema')
        asof=stamp(r['as_of_utc'])
        avail=stamp(r['finished_at_utc' if kind=='legacy' else 'available_at_utc'])
        if not asof<=avail<=now+60: raise ValueError('invalid report chronology')
        total=count(r,'market_count')
        if total<=0: raise ValueError('empty universe')
        fresh=count(r,'h1_count' if kind=='legacy' else 'fresh_h1_count')
        if fresh>total: raise ValueError('coverage exceeds universe')
        age=minutes(now,asof)
        info=dict(as_of_utc=r['as_of_utc'],age_minutes=age,completion_age_minutes=minutes(now,avail),
                  collection_minutes=minutes(avail,asof),market_count=total,h1_count=fresh,
                  h1_coverage=round(fresh/total,4),freshness_ok=age<FRESH_MIN)
        if age>=FRESH_MIN:
            issues.append(issue(kind+'_stale','critical' if age>=CRITICAL_MIN else 'warning',f'Cutoff age {age} minutes'))
        if fresh/total<.75:
            issues.append(issue(kind+'_low_h1_coverage','critical' if fresh/total<.5 else 'warning',f'{fresh}/{total} h1 coverage'))
        errors=r.get('api_errors',{})
        if not isinstance(errors,(dict,list)): raise ValueError('malformed api_errors')
        info['api_error_count']=len(errors)
        if errors: issues.append(issue(kind+'_api_errors','warning',f'{len(errors)} error entries'))
        if kind=='surge' and r.get('ticker_error'): issues.append(issue('surge_ticker_error','warning','Ticker feed error'))
    except (KeyError,TypeError,ValueError,AttributeError,OverflowError) as e:
        info['freshness_ok']=False
        issues.append(issue(kind+'_invalid','critical',str(e)[:160]))
    return info,issues

def assess_runs(runs,kind,now):
    if not isinstance(runs,list):
        return {},[issue(kind+'_run_status_unavailable','warning','Workflow listing unavailable')]
    # Manual historical replays can also succeed: do not infer report freshness from run success.
    rows=sorted((r for r in runs if r.get('event') in ('schedule','workflow_dispatch')),
                key=lambda r:r.get('created_at',''),reverse=True)
    if not rows: return {},[issue(kind+'_never_observed','warning','No production workflow run found')]
    latest=rows[0];issues=[]
    age=minutes(now,stamp(latest['created_at']))
    info={k:latest.get(k) for k in ('id','status','conclusion','event','created_at','html_url','head_sha')}
    info['run_age_minutes']=age
    if age>=FRESH_MIN: issues.append(issue(kind+'_run_delayed','critical' if age>=CRITICAL_MIN else 'warning',f'Last start {age} minutes ago'))
    if latest.get('status')=='completed' and latest.get('conclusion')!='success':
        issues.append(issue(kind+'_run_failed','warning',str(latest.get('conclusion'))))
    elif latest.get('status')!='completed' and age>=RUN_TIMEOUT_MIN:
        issues.append(issue(kind+'_run_stuck','warning',f'Pending or running {age} minutes'))
    return info,issues

def assess_cross_artifacts(artifacts,now):
    if not isinstance(artifacts,list):
        return {},[issue('cross_artifacts_unavailable','warning','Artifact listing unavailable')]
    valid=[a for a in artifacts if not a.get('expired') and a.get('name','').startswith('cross-publication-receipt-')]
    if not valid: return {},[issue('cross_no_receipt','warning','No confirmed publication receipt for latest successful production run')]
    latest=max(valid,key=lambda a:a['created_at'])
    age=minutes(now,stamp(latest['created_at']))
    issues=[]
    if age>=FRESH_MIN: issues.append(issue('cross_receipt_stale','critical' if age>=CRITICAL_MIN else 'warning',f'Receipt artifact age {age} minutes'))
    return {'artifact_id':latest['id'],'created_at':latest['created_at'],'age_minutes':age,
            'verification':'artifact_metadata_only_not_report_contents'},issues

class Github:
    def __init__(self,repo,token):
        self.repo=repo;self.token=token
    def get(self,path):
        url='https://api.github.com/repos/'+self.repo+'/'+path
        for n in range(3):
            try:
                with urlopen(Request(url,headers={'Authorization':'Bearer '+self.token,'Accept':'application/vnd.github+json','User-Agent':'surge-operations','X-GitHub-Api-Version':'2022-11-28'}),timeout=15) as r:
                    return json.load(r)
            except HTTPError as e:
                if e.code in (401,403,404) or n==2 or e.code<500 and e.code!=429: raise
            except OSError:
                if n==2: raise
            time.sleep(2**n)
        raise RuntimeError('unreachable')

def read(path):
    try: return json.loads(path.read_text(encoding='utf-8'))
    except (OSError,ValueError): return None

def build(client,root,branch,now):
    checks={};issues=[]
    for kind,name in [('legacy','latest.json'),('surge','surge_latest.json')]:
        checks[kind],err=assess_report(read(root/name),kind,now);issues.extend(err)
    for kind,workflow in WORKFLOWS.items():
        try:
            runs=client.get('actions/workflows/'+workflow+'/runs?branch='+branch+'&per_page=20')['workflow_runs']
            runs=[r for r in runs if r.get('head_branch')==branch]
        except (OSError,ValueError,KeyError,TypeError): runs=None
        checks[kind+'_workflow'],err=assess_runs(runs,kind,now);issues.extend(err)
        if kind=='cross':
            success=next((r for r in (runs or []) if r.get('event') in ('schedule','workflow_dispatch') and r.get('conclusion')=='success'),None)
            try: artifacts=client.get(f"actions/runs/{int(success['id'])}/artifacts?per_page=100")['artifacts'] if success else []
            except (OSError,ValueError,KeyError,TypeError): artifacts=None
            checks['cross_publication'],err=assess_cross_artifacts(artifacts,now);issues.extend(err)
    status='critical' if any(i['severity']=='critical' for i in issues) else 'warning' if issues else 'healthy'
    return {'schema_version':'operations-0.1','checked_at_utc':datetime.fromtimestamp(now,UTC).isoformat(),
            'status':status,'checks':checks,'issues':issues,
            'notes':['Freshness uses source cutoff, not file modification time.',
                     'Cross receipt verifies artifact metadata only, not payload or score.',
                     'Monitor observes GitHub scheduling; it cannot guarantee GitHub availability.']}

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--root',type=Path,default=Path('output'))
    p.add_argument('--output',type=Path,default=Path('ops-output/health.json'))
    a=p.parse_args()
    r=build(Github(os.environ['GITHUB_REPOSITORY'],os.environ['GH_TOKEN']),a.root,os.environ.get('DEFAULT_BRANCH','main'),time.time())
    a.output.parent.mkdir(parents=True,exist_ok=True)
    a.output.write_text(json.dumps(r,ensure_ascii=False,indent=2,allow_nan=False)+'\n')
    lines=['## Surge operations: '+r['status'],'','Checked: '+r['checked_at_utc'],'']
    lines.extend('- '+i['severity']+' / '+i['code']+': '+i['detail'] for i in r['issues'])
    print('\n'.join(lines))
    if os.environ.get('GITHUB_STEP_SUMMARY'):
        with open(os.environ['GITHUB_STEP_SUMMARY'],'a') as f:f.write('\n'.join(lines)+'\n')
    if r['status']=='critical':raise SystemExit('Critical operational health issue')
if __name__=='__main__':main()
