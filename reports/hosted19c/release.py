"""Allowlisted technical supplement. No API receipts, private outputs, assignments or secrets."""
from verify_hosted import *
from zipfile import ZipFile,ZipInfo,ZIP_DEFLATED
from datetime import datetime
import re
def build():
    files=[p for p in HERE.glob('*.py')]+list(HERE.glob('*.md'))
    files.extend(C/name for name in ['audit.py','batch.py','pipeline_v1.py','DESIGN.md','prospective.json','test_generation.py'])
    files.extend((R/'phase19a').glob('*.py'))
    files.extend([R/'phase19a/RUBRIC.md',ROOT/'requirements.txt',ROOT/'PROJECT_STATUS.md',ROOT/'FINAL_RESEARCH_REPORT.md',ROOT/'MANUSCRIPT_READINESS.md'])
    for folder in ['pilot_summary','full_summary']:
        files.extend(HERE/folder/name for name in ['usage.json','comparison.csv'])
    files.extend([HERE/'pilot_summary/paired.csv',HERE/'pilot_summary/comparison.svg'])
    data={f.relative_to(ROOT).as_posix():f.read_bytes() for f in files}
    secret=dotenv_values(ROOT/'.env',interpolate=False)['GROQ_API_KEY'].encode()
    require(secret and all(secret not in b and not re.search(rb'gsk_[a-zA-Z0-9]{20,}',b) for b in data.values()),'security check')
    data['CONTENTS.sha256']=''.join(hashlib.sha256(b).hexdigest()+'  '+p+'\n' for p,b in sorted(data.items())).encode()
    target=HERE/'technical_supplement.zip'
    with ZipFile(target,'x') as f:
        for name,b in sorted(data.items()):f.writestr(ZipInfo(name),b,compress_type=ZIP_DEFLATED)
    with ZipFile(target) as f:require(f.testzip() is None and all(f.read(name)==b for name,b in data.items()),'zip check')
    print('Verified supplement members',len(data))
if __name__=='__main__':
    ROOT=R.parent
    build()
