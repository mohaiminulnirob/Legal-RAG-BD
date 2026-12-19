import sys
from pathlib import Path
BASE=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(BASE/'phase18c1'))
from score import *
from review import inputs,compare,load
def context():
    keys,_=inputs()
    plans={row['query_id']:{s['step_id'] for s in row['generated']} for row in json.loads((BASE/'phase20a/A.json').read_bytes())}
    return keys,plans
if __name__=='__main__':
    stage=sys.argv[1]
    print(json.dumps(compare(stage,*(load(stage,Path(path),context())['rows'] for path in sys.argv[2:])),indent=2))

