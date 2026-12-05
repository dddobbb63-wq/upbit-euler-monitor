"""Independent public token catalog: exact name+symbol, not proof of identity."""
import json
from urllib.request import Request,urlopen
from urllib.error import HTTPError
from collections import defaultdict,Counter
from research.universe_chain import address
from surge.altcoin_coverage import PROJECTS
URL="https://api.coingecko.com/api/v3/coins/list?include_platform=true"
PLATFORMS={"ethereum":"ethereum","base":"base","arbitrum-one":"arbitrum","optimistic-ethereum":"optimism","polygon-pos":"polygon","solana":"solana","sui":"sui","binance-smart-chain":"bsc","avalanche":"avalanche"}
CAP=24*1024*1024

def key(s):
    return " ".join(s.casefold().split()) if isinstance(s,str) else ""

def match(rows,catalog):
    index=defaultdict(list);ids=set()
    for r in catalog:
        if not isinstance(r,dict) or not isinstance(r.get("id"),str) or r["id"] in ids:raise ValueError("Invalid catalog ID")
        ids.add(r["id"]);index[(key(r.get("symbol")),key(r.get("name")))].append(r)
    found={};states={};evidence={}
    for a,r in rows.items():
        n=key(r.get("name"));hits=index[(key(a),n)] if n else []
        method="exact_name_symbol"
        aliases={key(x) for x in PROJECTS.get(a,())}
        if not hits and n in aliases:
            hits=[x for alias in sorted(aliases-{n}) for x in index[(key(a),alias)]]
            method="reviewed_alias_symbol"
        if len(hits)!=1:
            states[a]="ambiguous" if hits else "no_exact_match";continue
        platforms=hits[0].get("platforms")
        if not isinstance(platforms,dict):states[a]="invalid_platforms";continue
        candidates=set()
        for k,v in platforms.items():
            net=PLATFORMS.get(k)
            if net:
                x=address(net,v)
                if x:candidates.add((net,x))
        if candidates:
            found[a]=sorted(candidates)
            evidence[a]={"catalog_id":hits[0]["id"],"catalog_name":hits[0]["name"],"method":method,
                         "source":"https://www.coingecko.com/en/coins/"+hits[0]["id"]}
        states[a]="candidate" if candidates and method=="exact_name_symbol" else "alias_candidate" if candidates else "no_supported_address"
    return found,{"status":"observed","states":dict(Counter(states.values())),"per_asset":states,"evidence":evidence}

def collect_catalog(rows):
    try:
        with urlopen(Request(URL,headers={"Accept":"application/json","User-Agent":"SurgeResearch/0.6"}),timeout=20) as r:
            body=r.read(CAP+1)
        if len(body)>CAP:raise ValueError("Catalog size")
        raw=json.loads(body)
        if not isinstance(raw,list):raise ValueError("Catalog format")
        candidates,summary=match(rows,raw)
        return candidates,summary
    except (OSError,ValueError,TypeError,KeyError) as e:
        return {},{"status":"unavailable","error":type(e).__name__,"http_status":e.code if isinstance(e,HTTPError) else None}
