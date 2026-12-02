"""One-off integrated probe; collect slower finalized data before market quotes."""
import json
import time
from pathlib import Path
from surge.onchain_erc20 import Client,collect,BLOCKS
from surge.onchain_anomaly import evaluate,WINDOWS,BUDGET
from surge.cross_venue import probe
from surge.integrated_shadow import assemble

def write(path,value):
    path.write_text(json.dumps(value,allow_nan=False),encoding='utf-8')

def main():
    root=Path('integrated-shadow-output');root.mkdir(exist_ok=False)
    chain=None;errors={}
    try:
        source=collect(Client(max_calls=BUDGET),block_count=WINDOWS*BLOCKS)
        write(root/'chain-source.json',source)
        chain=evaluate(source)
        write(root/'chain-summary.json',chain)
    except (OSError,ValueError,RuntimeError,KeyError,TypeError) as e:
        errors['chain']=str(e)[:300]
    market=probe()
    write(root/'market-source.json',market)
    report=assemble(market,chain,time.time())
    report['collection_errors']=errors
    write(root/'summary.json',report)
    print('INTEGRATED_SHADOW '+json.dumps(report,allow_nan=False),flush=True)
    if not report['coverage']['domestic_ready']:raise RuntimeError('No usable domestic observations')
    if not report['coverage']['all_families_ready']:raise RuntimeError('No usable three-family intersection')

if __name__=='__main__':main()
