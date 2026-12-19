"""Private, blinded supplement for checking span references in rejected raw responses."""
from summary import *
def index_packets(dest):
    for letter in 'AB':
        folder=dest/'private'/letter
        docs=[]
        for line in (folder/'answers.jsonl').read_bytes().splitlines():
            row=json.loads(line)
            mapping={}
            for k,(chunk,start,end) in spans(row['sources']).items():
                src=row['sources'][chunk]
                mapping[k]=dict(chunk=chunk,label=src['label'],start=start,end=end,excerpt=src['text'][start:end])
            docs.append(dict(code=row['code'],spans=mapping))
        save(folder/'span_index.jsonl',''.join(json.dumps(r)+'\n' for r in docs))
if __name__=='__main__':index_packets(Path(sys.argv[1]))
