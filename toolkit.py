"""Offline review toolkit. No external calls."""
import csv,json,argparse
from decimal import Decimal
from collections import defaultdict
def analyze(rows):
    buckets=defaultdict(lambda:{'bank':[],'book':[]}); seen=set()
    for r in rows:
        k=r['transaction_id']; amount=Decimal(r['amount'])
        if not k or k in seen or not amount.is_finite() or r['ledger'] not in ('bank','book') or not r['reference'] or not r['currency']: raise ValueError('Invalid transaction')
        seen.add(k)
        buckets[(r['reference'],amount,r['currency'])][r['ledger']].append(k)
    matches=[]; exceptions=[]
    for key,b in sorted(buckets.items()):
        if len(b['bank'])==len(b['book'])==1: matches.append(b)
        else: exceptions.append(dict(reference=key[0],reason='ambiguous' if max(map(len,b.values()))>1 else 'unmatched',**b))
    return dict(matches=matches,exceptions=exceptions,matched_count=len(matches))

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('input'); a=p.parse_args()
    with open(a.input,encoding='utf-8-sig',newline='') as f: rows=list(csv.DictReader(f))
    print(json.dumps(analyze(rows),indent=2))
if __name__=='__main__': main()
