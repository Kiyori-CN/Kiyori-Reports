"""Read matching ZIP payloads only. Inputs are the two APKs referenced in apk.json."""
from apk_facts import *
def compare(a,b):
    summary=defaultdict(Counter)
    same=[]
    with zipfile.ZipFile(a) as a1,zipfile.ZipFile(b) as b1:
        lookup={i.filename:i for i in b1.infolist()}
        for i in a1.infolist():
            j=lookup.get(i.filename)
            if j is None or i.file_size!=j.file_size or i.CRC!=j.CRC:continue
            with a1.open(i) as x,b1.open(j) as y:
                digest=fingerprint_entry(x)
                if digest!=fingerprint_entry(y):continue
            delta=i.compress_size-j.compress_size
            summary[bucket(i.filename)].update(entries=1,debug=i.compress_size,nightly=j.compress_size,difference=delta)
            if delta:
                same.append(dict(name=i.filename,sha256=digest,debug=i.compress_size,nightly=j.compress_size,difference=delta))
    return dict(byCategory=summary,largest=sorted(same,key=lambda x:-abs(x['difference']))[:60])
def fingerprint_entry(f):
    return hashlib.file_digest(f,'sha256').hexdigest()
if __name__=='__main__':
    sys.stdout.reconfigure(encoding='utf-8')
    census=json.loads(Path(__file__).with_name('apk.json').read_text(encoding='utf8'))
    files=[Path('build/android/app/outputs/apk')/k/f'app-{k}.apk' for k in ('debug','nightly')]
    def validate():
        for p,row in zip(files,census):
            with p.open('rb') as f:
                if fingerprint(f)!=row['sha256']:raise ValueError('sample changed')
    validate()
    result=compare(*files)
    validate()
    print(json.dumps(result,indent=2,ensure_ascii=False))
