"""Check rendered artifacts and source-data identities, then package the report."""
from pathlib import Path
import csv
import hashlib
import json
import statistics
import zipfile
from docx import Document
from pypdf import PdfReader

HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[1]
OUT=ROOT/'build/artifacts'
BASE=ROOT/'docs/measurements/2026-11-07/physical-profiles'
expected={
    ROOT/'docs/android-startup-guide/README.md':'664f61f7ab552efe2a6c52f79a2d9b32fce6832dee58c2e2f98ad47b3fe61962',
    ROOT/'docs/android-startup-guide/README.html':'e4d2957175dbb4001554d9d4d8d7d52ed21462574d89d9a98b3d2d1589517fd0'}
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
for path, digest in expected.items():
    assert sha(path)==digest, f'Protected README changed: {path}'

inputs={}
calculated={}
for name,folder,configs in [
    ('baseline',BASE/'phone-captured-idle','DE'),
    ('exploratory',BASE/'initial-display/exploratory','EF'),
    ('confirmation',BASE/'initial-display/confirmation','EF')]:
    raw=folder/'raw-runs.csv'; stats=folder/'statistics.json'
    rows=list(csv.DictReader(raw.open(encoding='utf-8-sig')))
    stored=json.loads(stats.read_text(encoding='utf-8-sig'))
    for item in stored:
        values=[float(r['milliseconds']) for r in rows if r['configuration']==item['configuration'] and r['metric']==item['metric']]
        assert len(values)==item['n']
        for field,value in [('medianMs',statistics.median(values)),('meanMs',statistics.mean(values)),('minimumMs',min(values)),('maximumMs',max(values))]:
            assert abs(value-item[field])<1e-6, (name,field)
    calculated[name]={}
    for metric in ['timeToInitialDisplayMs','timeToFullDisplayMs']:
        med=[next(s['medianMs'] for s in stored if s['configuration']==c and s['metric']==metric) for c in configs]
        calculated[name][metric]=100*(med[0]-med[1])/med[0]
    inputs[str(raw.relative_to(ROOT))]=sha(raw)
    inputs[str(stats.relative_to(ROOT))]=sha(stats)
assert round(calculated['baseline']['timeToInitialDisplayMs'],2)==12.95
assert round(calculated['baseline']['timeToFullDisplayMs'],2)==22.86
assert round(calculated['exploratory']['timeToInitialDisplayMs'],2)==20.49
assert round(calculated['exploratory']['timeToFullDisplayMs'],2)==18.52
assert round(calculated['confirmation']['timeToInitialDisplayMs'],2)==7.66
assert round(calculated['confirmation']['timeToFullDisplayMs'],2)==11.05

docx=OUT/'bao-cao-baseline-startup-food-app.docx'
pdf=docx.with_suffix('.pdf')
document=Document(docx)
reader=PdfReader(pdf)
page_text=[p.extract_text() for p in reader.pages]
assert len(reader.pages)==26, 'Check Word pagination after changes'
assert all(len(t.split())>40 for t in page_text), 'Nearly empty page detected'
assert len(document.inline_shapes)==10
assert len(document.tables)==12
all_text='\n'.join(page_text)
for phrase in ['7,66%','11,05%','12,95%','22,86%','20,49%','18,52%','Tài liệu tham khảo','ReportDrawn']:
    assert phrase in all_text, phrase
assert 'Tóm tắt' in page_text[2] and '26' in page_text[2], 'TOC must be updated'

result={'status':'PASS','pdf_pages':len(reader.pages),'figures':len(document.inline_shapes),
        'tables':len(document.tables),'protected_readmes_unchanged':True,
        'data_checks':'Raw counts, medians, means, minima, maxima and reported percentage reductions match.',
        'median_reductions_percent':calculated,'input_sha256':inputs,
        'artifacts':{p.name:{'bytes':p.stat().st_size,'sha256':sha(p)} for p in [docx,pdf]},
        'limits':'This validates document/data consistency, not statistical significance or a new benchmark.'}
quality=OUT/'bao-cao-kiem-tra.json'
quality.write_text(json.dumps(result,ensure_ascii=False,indent=2),encoding='utf-8')
archive=OUT/'bao-cao-food-app.zip'
files={f'outputs/{p.name}':p for p in [docx,pdf,quality]}
for path in HERE.rglob('*'):
    if path.is_file() and '__pycache__' not in path.parts:
        files[f'docs/paper/{path.relative_to(HERE).as_posix()}']=path
for folder in [BASE/'phone-captured-idle',BASE/'initial-display/exploratory',BASE/'initial-display/confirmation']:
    for name in ['raw-runs.csv','statistics.json','methodology.json','audit.json']:
        path=folder/name
        files[path.relative_to(ROOT).as_posix()]=path
manifest={name:sha(path) for name,path in files.items()}
with zipfile.ZipFile(archive,'w',zipfile.ZIP_DEFLATED) as z:
    for name,path in files.items(): z.write(path,name)
    z.writestr('SHA256SUMS.json',json.dumps(manifest,indent=2))
with zipfile.ZipFile(archive) as z:
    assert z.testzip() is None
    for name,digest in manifest.items(): assert hashlib.sha256(z.read(name)).hexdigest()==digest
print(json.dumps({'status':'PASS','pages':len(reader.pages),'figures':10,'tables':12,'zip_bytes':archive.stat().st_size}))
