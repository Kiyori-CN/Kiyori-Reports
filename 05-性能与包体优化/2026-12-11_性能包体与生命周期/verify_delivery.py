import csv, hashlib, json, pathlib, subprocess, zipfile
from html.parser import HTMLParser

OUT=pathlib.Path(__file__).parent
ROOT=pathlib.Path('D:/10_Project/Kiyori')
NAME='Kiyori-performance-size-audit-2026-12-11'

class Inspector(HTMLParser):
    def __init__(self):super().__init__();self.ids=[];self.local_links=[];self.tables=0;self.headings=0
    def handle_starttag(self,tag,attrs):
        a=dict(attrs)
        if 'id' in a:self.ids.append(a['id'])
        if tag=='a' and a.get('href','').startswith('#'):self.local_links.append(a['href'][1:])
        if tag=='table':self.tables+=1
        if tag in ('h1','h2','h3'):self.headings+=1

report=OUT/(NAME+'.html');parser=Inspector();parser.feed(report.read_text(encoding='utf8'));parser.close()
assert len(parser.ids)==len(set(parser.ids)), 'duplicate HTML anchors'
assert set(parser.local_links)<=set(parser.ids), 'broken table of contents'
assert parser.tables==15
with (OUT/'tool-lifecycles.csv').open(encoding='utf-8-sig',newline='') as f:assert len(list(csv.reader(f)))==28
with (OUT/'findings.csv').open(encoding='utf-8-sig',newline='') as f:assert len(list(csv.reader(f)))==17
e=json.loads((OUT/'apk-evidence.json').read_text(encoding='utf8'))
with pathlib.Path(e['apk']).open('rb') as f:current_hash=hashlib.file_digest(f,'sha256').hexdigest()
assert current_hash==e['sha256'],'APK changed during audit'
head=subprocess.check_output(['git','rev-parse','HEAD'],cwd=ROOT,text=True).strip()
status=subprocess.check_output(['git','status','--short','--branch'],cwd=ROOT,text=True)
submodule=subprocess.check_output(['git','submodule','status','libraries/terminal'],cwd=ROOT,text=True).strip()
validation=json.loads((OUT/'report-validation.json').read_text(encoding='utf8'))
validation.update({'html_table_of_contents':'passed','html_tables':parser.tables,'html_anchors':len(parser.ids),'csv_row_counts':'passed','apk_hash_rechecked':current_hash,'final_head':head,'final_git_status':status,'terminal_submodule':submodule})
(OUT/'report-validation.json').write_text(json.dumps(validation,ensure_ascii=False,indent=2),encoding='utf8')
files=[NAME+'.html',NAME+'.txt','apk-evidence.json','apk-evidence-initial.json','native-evidence.json','native-evidence-initial.json','apk-drift-check.json','zip-layout-evidence.json','source-inventory.json','apk-components.csv','tool-lifecycles.csv','findings.csv','report-validation.json','audit_apk.py','audit_native.py','audit_zip_layout.py','audit_inventory.py','read_source.py','render_report.py','verify_delivery.py']
manifest={'title':'Kiyori性能、包体与生命周期只读审计','source_head':head,'apk_sha256':current_hash,'files':{}}
for name in files:
    p=OUT/name
    with p.open('rb') as f:sha=hashlib.file_digest(f,'sha256').hexdigest()
    manifest['files'][name]={'bytes':p.stat().st_size,'sha256':sha}
(OUT/'delivery-manifest.json').write_text(json.dumps(manifest,ensure_ascii=False,indent=2),encoding='utf8')
bundle=OUT/(NAME+'-bundle.zip')
with zipfile.ZipFile(bundle,'w',compression=zipfile.ZIP_DEFLATED,compresslevel=6) as z:
    for name in files+['delivery-manifest.json']:z.write(OUT/name,arcname=name)
with zipfile.ZipFile(bundle) as z:assert z.testzip() is None
print(json.dumps({'validation':validation,'bundle':str(bundle),'bundle_bytes':bundle.stat().st_size,'text_bytes':source_size if (source_size:=(OUT/(NAME+'.txt')).stat().st_size) else 0,'html_bytes':report.stat().st_size,'artifacts':len(files)+1},ensure_ascii=False,indent=2))
