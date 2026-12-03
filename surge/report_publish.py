"""Publish only generated reports onto the current remote branch without force."""
import argparse
from pathlib import Path
import re
import subprocess
from tempfile import TemporaryDirectory

REPORTS={
 'surge':('output/surge_latest.json','output/surge_all_scores.json',
          'output/surge_latest.md','output/backtest_summary.json'),
 'euler':('output/latest.json','output/latest.md','output/all_scores.json'),
}
MESSAGES={'surge':'Update hourly Surge report','euler':'Update hourly Upbit scan'}
MAX_ATTEMPTS=3

def git(root,*args,check=True):
    return subprocess.run(['git','-C',str(root),*args],capture_output=True,
                          text=True,check=check,timeout=90)

def fetch_head(root,branch):
    git(root,'fetch','--no-tags','origin','refs/heads/'+branch)
    sha=git(root,'rev-parse','FETCH_HEAD').stdout.strip()
    if not re.fullmatch('[a-f0-9]{40}',sha):raise ValueError('Invalid remote SHA')
    return sha

def unchanged(root,base,remote,paths):
    r=git(root,'diff','--quiet',base,remote,'--',*paths,check=False)
    if r.returncode not in (0,1):raise RuntimeError('Cannot establish remote report parity')
    return r.returncode==0

def publish(root,branch,kind):
    if not re.fullmatch('[A-Za-z0-9_.-]+',branch) or branch.startswith('-'):
        raise ValueError('Invalid publication branch')
    root=Path(root).resolve();paths=REPORTS[kind]
    base=git(root,'rev-parse','HEAD').stdout.strip()
    # Freeze the generated output before touching any remote state.
    payload={}
    for p in paths:
        src=root/p
        if not src.is_file() or src.is_symlink() or src.resolve()!=src:
            raise ValueError('Invalid generated report: '+p)
        payload[p]=src.read_bytes()
    for attempt in range(MAX_ATTEMPTS):
        remote=fetch_head(root,branch)
        if not unchanged(root,base,remote,paths):
            # Another writer changed these reports after this scan began.
            # Never overwrite, even when the remote timestamp looks older.
            raise RuntimeError('Remote report changed during collection; refusing overwrite')
        with TemporaryDirectory() as tmp:
            work=Path(tmp)/'publish'
            git(root,'worktree','add','--detach',str(work),remote)
            try:
                for p,data in payload.items():
                    dest=work/p
                    if dest.is_symlink() or dest.resolve()!=dest:
                        raise ValueError('Unexpected remote report path')
                    dest.parent.mkdir(parents=True,exist_ok=True)
                    dest.write_bytes(data)
                git(work,'add','--',*paths)
                r=git(work,'diff','--cached','--quiet',check=False)
                if r.returncode==0:return None
                if r.returncode!=1:raise RuntimeError('Cannot inspect staged report')
                git(work,'commit','-m',MESSAGES[kind])
                commit=git(work,'rev-parse','HEAD').stdout.strip()
                result=git(work,'push','origin','HEAD:refs/heads/'+branch,check=False)
                if result.returncode==0:return commit
                # Retry only on proven remote movement. Ambiguous success is
                # acknowledged only when the exact commit is reachable.
                current=fetch_head(root,branch)
                ancestry=git(root,'merge-base','--is-ancestor',commit,current,check=False)
                if ancestry.returncode==0:return commit
                if ancestry.returncode!=1:raise RuntimeError('Cannot verify push acknowledgement')
                if current==remote or attempt+1==MAX_ATTEMPTS:
                    raise RuntimeError('Report publication failed: '+result.stderr[-500:])
            finally:
                git(root,'worktree','remove','--force',str(work))
    raise RuntimeError('Publication attempts exhausted')

def main():
    p=argparse.ArgumentParser();p.add_argument('kind',choices=tuple(REPORTS))
    p.add_argument('--branch',required=True);a=p.parse_args()
    sha=publish(Path.cwd(),a.branch,a.kind)
    if sha is not None:print(sha)
if __name__=='__main__':main()
