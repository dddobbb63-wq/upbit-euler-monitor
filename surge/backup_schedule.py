"""Bound scheduled verified backups to two UTC windows per day."""
import argparse
from datetime import datetime,timezone
import json
from pathlib import Path
from surge.market import utc

def slot(moment):
    if moment.tzinfo is None:raise ValueError('Timezone-aware backup timestamp required')
    moment=moment.astimezone(timezone.utc)
    return moment.strftime('%Y-%m-%d')+('T18' if moment.hour>=18 else 'T00')

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--manifest',type=Path)
    a=p.parse_args()
    moment=utc(json.loads(a.manifest.read_text())['created_at_utc']) if a.manifest else datetime.now(timezone.utc)
    print(slot(moment))
if __name__=='__main__':main()
