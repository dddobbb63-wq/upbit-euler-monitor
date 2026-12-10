"""Operator-host bounded supervisor; no process deployment or hidden scheduler."""
import argparse
import json
from pathlib import Path
import shutil
import subprocess
import sys
import time
from surge.realtime_rotation import atomic

MIN_FREE=2*1024**3
MAX_FAILURES=3

def run(root,cycles,seconds,runner=subprocess.run,sleep=time.sleep,free=lambda p:shutil.disk_usage(p).free,*,reset_failures=False,limit=24):
    if not 1<=cycles<=48 or not 90<=seconds<=3000 or type(limit) is not int or limit not in (24,48):raise ValueError('Invalid supervisor budget')
    import fcntl
    root.mkdir(parents=True,exist_ok=True)
    with (root/'supervisor.lock').open('a') as lock:
        fcntl.flock(lock,fcntl.LOCK_EX|fcntl.LOCK_NB)
        state=root/'supervisor.json';saved=json.loads(state.read_text()) if state.exists() else {'next_slot':0}
        slot=saved['next_slot'];failures=0 if reset_failures else saved.get('consecutive_failures',0)
        if type(slot) is not int or slot<0 or type(failures) is not int or not 0<=failures<=MAX_FAILURES:raise ValueError('Invalid supervisor state')
        if saved.get('verification_limit',limit)!=limit and not reset_failures:
            raise ValueError('Verification budget changed; explicit reset required')
        if failures>=MAX_FAILURES:return 'failure_limit'
        for i in range(cycles):
            if free(root)<MIN_FREE:
                atomic(state,{'status':'disk_low','next_slot':slot,'verification_limit':limit,'consecutive_failures':failures,'updated_at':time.time()});return 'disk_low'
            out=root/f'cycle-{slot}-{time.time_ns()}'
            atomic(state,{'status':'running','next_slot':slot,'verification_limit':limit,'consecutive_failures':failures,'output':str(out),'updated_at':time.time()})
            try:
                r=runner([sys.executable,'-m','surge.realtime_universe_joint','--seconds',str(seconds),'--slot',str(slot),'--limit',str(limit),'--output',str(out)],timeout=seconds+240,check=False)
                ok=r.returncode==0
            except (OSError,subprocess.TimeoutExpired):ok=False
            if ok:
                slot+=1;failures=0
                atomic(state,{'status':'completed','next_slot':slot,'verification_limit':limit,'consecutive_failures':0,'output':str(out),'updated_at':time.time()})
            else:
                failures+=1
                atomic(state,{'status':'cycle_failed','next_slot':slot,'verification_limit':limit,'output':str(out),'consecutive_failures':failures,'updated_at':time.time()})
                if failures>=MAX_FAILURES:return 'failure_limit'
            if i+1<cycles:sleep(min(120,30*2**failures))
        return 'done' if failures==0 else 'cycle_failed'
def main():
    p=argparse.ArgumentParser();p.add_argument('--root',type=Path,required=True);p.add_argument('--cycles',type=int,default=24);p.add_argument('--seconds',type=int,default=3000);p.add_argument('--reset-failures',action='store_true');p.add_argument('--limit',type=int,choices=(24,48),default=24);a=p.parse_args()
    if run(a.root,a.cycles,a.seconds,reset_failures=a.reset_failures,limit=a.limit)!='done':raise SystemExit(1)
if __name__=='__main__':main()
