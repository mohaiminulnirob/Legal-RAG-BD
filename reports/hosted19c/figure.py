"""SVG paired panel, always using the same four-question denominator per arm."""
from pathlib import Path
from xml.etree import ElementTree as ET
import csv,sys
from collections import Counter
H=Path(__file__).resolve().parent
names={'single':'Conventional','control_original':'Original adaptive','experimental_original':'Candidate','memory':'LLM-only'}
def draw(folder):
    with (folder/'assignments.csv').open() as f:rows=list(csv.DictReader(f))
    svg=ET.Element('svg',xmlns='http://www.w3.org/2000/svg',width='990',height='485',viewBox='0 0 990 485')
    def label(x,y,t,size=16,color='#163651',weight='normal'):
        ET.SubElement(svg,'text',x=str(x),y=str(y),fill=color,style=f'font:{weight} {size}px Arial,sans-serif').text=t
    def rect(x,y,w,h,color):
        ET.SubElement(svg,'rect',x=str(x),y=str(y),width=str(w),height=str(h),fill=color)
    rect(0,0,990,485,'white')
    label(28,37,'Generated answer reliability on the four pilot questions',24,weight='bold')
    label(28,68,'q001, q043, q048 and q049     /     Scheduled outputs per system',16)
    label(28,113,'System',17,weight='bold')
    for j,x in enumerate(['Provider completed','Strict validator passed']):
        label(260+360*j,113,x,17,weight='bold')
    for i,arm in enumerate(names):
        sub=[r for r in rows if r['arm']==arm]
        assert len(sub)==4
        y=145+i*68
        label(28,y+19,names[arm])
        for j,(old,new,target) in enumerate([('historical_provider','completed','completed'),('historical_valid','passed','True')]):
            x=260+360*j
            for idx,(field,yes,color) in enumerate([(old,target,'#356493'),(new,'True','#05766c')]):
                n=sum(r[field]==yes for r in sub)
                complete=all(r['state']=='returned' for r in sub) if idx else all(r['historical_provider'] for r in sub)
                y0=y+idx*21
                rect(x,y0,227,13,'#e7eef3')
                if complete:rect(x,y0,227*n/4,13,color)
                label(x+237,y0+13,f'{n}/4' if complete else 'pending',15)
    for j,(name,color) in enumerate([('19B historical','#356493'),('19C.1 pilot','#05766c')]):
        rect(30+j*210,418,13,13,color)
        label(50+j*210,431,name)
    label(28,465,'Different technical contracts. Shared requests count in each assigned arm. No independent legal ratings.',15)
    with (folder/'comparison.svg').open('xb') as f:ET.ElementTree(svg).write(f,encoding='utf8',xml_declaration=True)
    ET.parse(folder/'comparison.svg')
if __name__=='__main__':draw(Path(sys.argv[1]))
