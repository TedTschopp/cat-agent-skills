"""Search the bundled AI-UX release. No network calls or writes."""
import argparse
import json
from pathlib import Path
import re
import sys

def terms(s):
    return re.findall(r'[^\W_]+', s.casefold())

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("query", nargs="+", help="Pattern ID or text")
    parser.add_argument("--limit", type=int, default=10)
    args = parser.parse_args()
    package = json.loads((Path(__file__).resolve().parents[1]/'references'/'patterns.json').read_text(encoding='utf8'))
    query = " ".join(args.query).strip().casefold()
    words = [t for t in terms(query) if t not in {"a","an","for","how","to","the","can","i","and","my","is","do","users","user","let","me","ask","show","someone","when","this","it","from","in"}] or terms(query)
    matches = []
    for row in package['patterns']:
        uid = row['id'].casefold()
        if query==uid:
            print(json.dumps(dict(release=package["version"],pattern=row),indent=2,ensure_ascii=False))
            return 0
        if re.fullmatch(r'ux\d+',query):
            continue
        title = row['name'].casefold()
        alias = ' '.join(row['aliases']).casefold()
        checks = ' '.join(f['name']+' '+f['detect'] for f in row['failures'])
        data = ' '.join([title,alias,row['category'],row['description'],row['guidance'],checks]).casefold()
        if words and all(w in data for w in words):
            exact_alias = any(query==a.casefold() for a in row['aliases'])
            score = 30*(query==title)+20*exact_alias+15*(query in title)+sum(4*(w in title)+2*(w in alias) for w in words)
            matches.append((-score,row['id'],row))
    out=[{k:r[k] for k in ('id','name','description','url','status','discouraged')} for _,_,r in sorted(matches)[:max(1,args.limit)]]
    print(json.dumps({'release':package['version'],'matches':out},indent=2,ensure_ascii=False))
    return 0 if out else 1

if __name__ == '__main__':
    sys.exit(main())
