"""Counts on exactly the same 16 development assignments."""
from compare import *
def draw():
    rows,data,diag,packets=compile_results()
    require(closed(rows),'unexpected schedule')
    parts=['<svg xmlns="http://www.w3.org/2000/svg" width="900" height="352" viewBox="0 0 900 352" font-family="Arial,sans-serif" fill="#172b40"><rect width="900" height="352" fill="#f5f8fb"/>']
    def label(x,y,t,size=15,weight=400):
        parts.append(f'<text x="{x}" y="{y}" font-size="{size}" font-weight="{weight}">{t}</text>')
    label(28,37,'What passed on the four repeated development questions?',23,700)
    label(28,65,'Each bar represents 16 assignments. Shared requests count once per assigned system.')
    colors=['#16567e','#298779','#c0cddd','#be6444']
    for i,version in enumerate(('19B','19C.1','19C.2')):
        group=[x for x in data if x['version']==version and x['query'] in REPEAT]
        counts=[sum(r['passed'] and not r['local'] for r in group),sum(r['passed'] and r['local'] for r in group),sum(bool(r['completed']) and not r['passed'] for r in group)]
        counts.append(16-sum(counts))
        y=94+54*i
        label(28,y+24,version,16,700)
        x=125
        for n,c in zip(counts,colors):
            for j in range(n):
                parts.append(f'<rect x="{x}" y="{y}" width="37" height="34" rx="3" fill="{c}"/>')
                x+=40
        label(790,y+24,f'{sum(counts[:2])}/16',17,700)
    for x,c,t in zip([28,223,399,647],colors,['Hosted pass','Local pass','Complete but rejected','Incomplete or HTTP error']):
        parts.append(f'<rect x="{x}" y="264" width="15" height="15" fill="{c}"/>')
        label(x+21,277,t,14)
    label(28,321,'Strict technical checks differ by version. A pass can be an abstention. Legal correctness is unassessed.',15)
    save(HERE/'matched.svg',''.join(parts)+'</svg>')
if __name__=='__main__':draw()
