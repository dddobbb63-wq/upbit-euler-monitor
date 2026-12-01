"""Strict same-attempt artifact assembly and research fusion receipts."""
import argparse
from datetime import datetime, timezone
from hashlib import sha256
import json
from pathlib import Path
import re
from tempfile import TemporaryDirectory
from zipfile import ZipFile

from surge.spot_futures import FILES, fuse
from surge.cross_publication_eval import stamp

GROUPS = {'spot':('spot',), 'futures':('binance','alternatives','history'),
          'flow':('flow',), 'liquidation':('liquidation',)}
MAX_MEMBER = 32*1024*1024


def digest(raw):
    return sha256(raw).hexdigest()


def atomic_json(path,data):
    path.parent.mkdir(parents=True,exist_ok=True)
    with TemporaryDirectory(dir=path.parent) as tmp:
        p=Path(tmp)/'data.json'
        p.write_text(json.dumps(data,indent=2,allow_nan=False)+'\n',encoding='utf-8')
        p.replace(path)


def load_artifact(path,group):
    allowed={FILES[k]:k for k in GROUPS[group]}
    found={}
    with ZipFile(path) as archive:
        for info in archive.infolist():
            if info.is_dir():
                continue
            # Only flat expected names from our dedicated JSON artifacts.
            if info.filename not in allowed or info.filename in found or info.file_size>MAX_MEMBER:
                raise ValueError('Unexpected, duplicate or oversized artifact member')
            raw=archive.read(info)
            found[info.filename]=(json.loads(raw),digest(raw))
    return {allowed[n]:v for n,v in found.items()}


def assemble(directory,artifact_ids,run,attempt,scope,event,decision):
    if not (str(run).isdigit() and str(attempt).isdigit() and
            scope and event in ('schedule','workflow_dispatch','pull_request')):
        raise ValueError('Invalid run identity')
    inputs={}
    sources={}
    for group in GROUPS:
        aid=artifact_ids.get(group)
        if not aid:
            continue
        if not re.fullmatch(r'[1-9][0-9]*',str(aid)):
            raise ValueError('Invalid artifact ID')
        for key,(report,checksum) in load_artifact(directory/(group+'.zip'),group).items():
            inputs[key]=report
            sources[key]={'artifact_id':str(aid),'sha256':checksum}
    result=fuse(inputs,decision)
    result['provenance']={'run_id':str(run),'run_attempt':str(attempt),'scope':scope,
                          'event':event,'sources':sources}
    return result


def receipt(report_path,artifact_id,now):
    raw=report_path.read_bytes()
    report=json.loads(raw)
    p=report['provenance']
    if not re.fullmatch(r'[1-9][0-9]*',str(artifact_id)):
        raise ValueError('Invalid output artifact ID')
    if not stamp(report['decision_utc'])<=now:
        raise ValueError('Publication precedes decision')
    return {'schema_version':'fusion-receipt-0.1','artifact_id':str(artifact_id),
            'run_id':p['run_id'],'run_attempt':p['run_attempt'],'scope':p['scope'],
            'event':p['event'],'report_sha256':digest(raw),'decision_utc':report['decision_utc'],
            'spot_cutoff_utc':report['spot_cutoff_utc'],
            'publication_confirmed_utc':datetime.fromtimestamp(now,timezone.utc).isoformat(),
            'status':report['status']}


def main():
    p=argparse.ArgumentParser(description=__doc__)
    sub=p.add_subparsers(dest='cmd',required=True)
    a=sub.add_parser('assemble')
    a.add_argument('--directory',type=Path,required=True)
    a.add_argument('--run',required=True)
    a.add_argument('--attempt',required=True)
    a.add_argument('--scope',required=True)
    a.add_argument('--event',required=True)
    for group in GROUPS:
        a.add_argument('--'+group,default='')
    a.add_argument('--output',type=Path,required=True)
    b=sub.add_parser('receipt')
    b.add_argument('--report',type=Path,required=True)
    b.add_argument('--artifact-id',required=True)
    b.add_argument('--output',type=Path,required=True)
    args=p.parse_args()
    now=datetime.now(timezone.utc).timestamp()
    if args.cmd=='assemble':
        data=assemble(args.directory,{g:getattr(args,g) for g in GROUPS},args.run,
                      args.attempt,args.scope,args.event,now)
    else:
        if args.report.resolve()==args.output.resolve():
            p.error('Report and receipt must differ')
        data=receipt(args.report,args.artifact_id,now)
    atomic_json(args.output,data)
    print(json.dumps({'status':data['status'],'coverage':data.get('coverage')}))


if __name__=='__main__':
    main()
