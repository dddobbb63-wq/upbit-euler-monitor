"""Immutable pre-outcome research receipts; no orders, alerts or score writes."""
import argparse
from datetime import datetime, timezone
from collections import Counter
from hashlib import sha256
import json
import os
from pathlib import Path
from urllib.parse import urlencode
import re
import time

from surge.integrated_shadow import MAX_MARKET_AGE
from surge.microstructure_fusion import assemble, capture
from surge.market import utc
from surge.shadow_auto_eval import api, artifacts, download, members

WORKFLOW = '.github/workflows/flow-decision-ledger.yml'
ZIP_MAX = 16 * 1024 * 1024
VERSION = 'flow_decisions_ledger_v1'
MODEL_REVISION = '1ceafbb48e176c94e74c54e8c6aa231ee84c6092'


def canonical(obj):
    return json.dumps(obj, sort_keys=True, separators=(',', ':'), allow_nan=False).encode()


def digest(obj):
    return sha256(canonical(obj)).hexdigest()


def decision(snapshot, now):
    p = assemble(snapshot, now)
    r = p['rankings']
    rows = []
    for x in p['rows']:
        market = x['asset']
        verified = x['flow_bonus'] is not None
        rows.append({
            'market': market, 'trade_evidence': x['flow_status'], 'book_evidence': x['book_status'],
            'reason': ('not_comparable_data_not_verified' if not verified else
                       'confirmed_flow_bonus' if x['flow_bonus'] > 0 else 'verified_no_positive_flow_bonus'),
            'baseline_selected': market in r['domestic_common'],
            'flow_selected': market in r['flow_common'],
        })
    status = ('not_ready' if p['status'] != 'ready' else
              'no_comparable_pool' if not p['competitive'] else
              'different_picks' if p['rank_changed'] else 'same_pick')
    return {
        'mode': VERSION, 'model_revision': MODEL_REVISION, 'cutoff': p['cutoff'],
        'generated_at': p['generated_at'], 'source_sha256': digest(snapshot),
        'prediction_sha256': digest(p), 'status': status, 'rows': rows,
        'rankings': r, 'promotion_allowed': False,
    }


def validate_local(entry):
    """Validate already downloaded records. Only authenticated manifests belong here."""
    from math import isfinite
    snapshot, manifest, receipt = (entry[k] for k in ('snapshot','decision','receipt'))
    if (manifest.get('mode') != VERSION or manifest.get('model_revision') != MODEL_REVISION
            or not re.fullmatch(r'sha256:[0-9a-f]{64}', receipt.get('sha256',''))
            or type(receipt.get('artifact_id')) is not int or receipt['artifact_id'] <= 0
            or type(receipt.get('published_at')) not in (int,float) or not isfinite(receipt['published_at'])):
        raise ValueError('Invalid receipt envelope')
    g, t, pub = manifest['generated_at'], manifest['cutoff'], receipt['published_at']
    if not t <= g <= pub <= t+MAX_MARKET_AGE:
        raise ValueError('Invalid publication chronology')
    if manifest != decision(snapshot, g):
        raise ValueError('Cannot reproduce frozen decision')
    return manifest, receipt


def earliest_cohorts(entries):
    cohorts = {}
    ids = {}
    for v in entries:
        m, r = validate_local(v)
        aid, t = r['artifact_id'], m['cutoff']
        identity = digest(v)
        if aid in ids:
            if ids[aid] != identity:
                raise ValueError('Conflicting copies of one artifact')
            continue
        ids[aid] = identity
        prev = cohorts.get(t)
        if prev is None or (r['published_at'],aid) < (prev['receipt']['published_at'],prev['receipt']['artifact_id']):
            cohorts[t] = v
    return [cohorts[t] for t in sorted(cohorts)],len(ids)-len(cohorts)


def summarize(entries):
    selected, duplicates = earliest_cohorts(entries)
    cohorts = {v['decision']['cutoff']:(v['decision'],v['receipt']) for v in selected}
    counts = Counter(m['status'] for m,r in cohorts.values())
    days = {int(r['published_at']//86400) for m,r in cohorts.values() if m['status']=='different_picks'}
    return {'mode':'flow_ledger_index_research_only','unique_cutoffs':len(cohorts),'states':dict(counts),
            'distinct_changed_days':len(days),'kept_artifacts':[cohorts[t][1]['artifact_id'] for t in sorted(cohorts)],
            'duplicate_receipts_ignored':duplicates,'promotion_allowed':False}



def verified_remote_entries(repo, pages, not_before=None):
    """Use only scheduled/manual default-branch captures, not this PR's smoke runs."""
    repository = api(f'repos/{repo}')
    rid, branch = repository['id'], repository['default_branch']
    if not re.fullmatch(r'[A-Za-z0-9_.-]+',branch) or not 1 <= pages <= 8:
        raise ValueError('Unsupported branch or page budget')
    entries, excluded = [], Counter()
    for page in range(1,pages+1):
        query = dict(branch=branch,status='success',per_page=50,page=page)
        if not_before is not None:
            query['created'] = '>=' + datetime.fromtimestamp(not_before,timezone.utc).strftime('%Y-%m-%dT%H:%M:%SZ')
        runs = api(f'repos/{repo}/actions/workflows/flow-decision-ledger.yml/runs?'+urlencode(query))['workflow_runs']
        for run in runs:
            if (run.get('repository',{}).get('id') != rid or run.get('head_repository',{}).get('id') != rid
                    or run.get('head_branch') != branch or run.get('event') not in ('schedule','workflow_dispatch')
                    or run.get('conclusion') != 'success' or run.get('path','').split('@')[0] != WORKFLOW):
                excluded['nonproduction_capture_workflow'] += 1
                continue
            aa = artifacts(repo,run,f"flow-decision-{run['id']}-1",ZIP_MAX)
            if len(aa) != 1:
                excluded['missing_expired_or_ambiguous'] += 1
                continue
            a, blob = download(repo,aa[0],run,rid,ZIP_MAX)
            raw = members(blob,{'snapshot.json':32*1024*1024,'decision.json':128*1024})
            entry = {'snapshot':json.loads(raw['snapshot.json']),'decision':json.loads(raw['decision.json']),
                     'receipt':{'artifact_id':a['id'],'sha256':a['digest'],
                                'published_at':utc(a['created_at']).timestamp()+1}}
            if entry['receipt']['published_at'] < utc(run['run_started_at']).timestamp():
                raise ValueError('Artifact predates run')
            try:
                validate_local(entry)
            except ValueError:
                excluded['invalid_or_stale_receipt'] += 1
                continue
            if not_before is None or entry['receipt']['published_at'] >= not_before:
                entries.append(entry)
        if len(runs)<50:
            break
    return entries,dict(excluded)


def verified_remote_index(repo, pages):
    entries,excluded = verified_remote_entries(repo,pages)
    return {**summarize(entries),'excluded':excluded,'page_budget':pages}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest='mode',required=True)
    commands.add_parser('capture').add_argument('--output',type=Path,required=True)
    commands.add_parser('index').add_argument('receipt_files', type=Path, nargs='+')
    commands.add_parser('github-index').add_argument('--pages', type=int, choices=range(1,9), default=8)
    a = parser.parse_args()
    if a.mode == 'github-index':
        print(json.dumps(verified_remote_index(os.environ['GITHUB_REPOSITORY'], a.pages),allow_nan=False))
        return
    if a.mode == 'index':
        print(json.dumps(summarize([json.loads(p.read_text()) for p in a.receipt_files]),allow_nan=False))
        return
    snapshot = capture()
    frozen = decision(snapshot,time.time())
    a.output.mkdir(parents=True,exist_ok=False)
    (a.output/'snapshot.json').write_bytes(canonical(snapshot))
    (a.output/'decision.json').write_bytes(canonical(frozen))
    print('FLOW_LEDGER_DECISION '+canonical(frozen).decode(),flush=True)


if __name__ == '__main__':
    main()
