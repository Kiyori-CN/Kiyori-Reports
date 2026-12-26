import collections, json, pathlib, subprocess, zipfile, hashlib
ROOT=pathlib.Path('D:/10_Project/Kiyori'); OUT=pathlib.Path(__file__).parent
files=subprocess.check_output(['rg','--files','apps/android/src','libraries','crates','buildSrc','tools'],cwd=ROOT,text=True).splitlines()
groups=collections.defaultdict(lambda:[0,0,0]); large=[]
for f in files:
    p=ROOT/f
    if p.suffix not in ('.kt','.java','.rs','.cpp','.c','.h','.kts'): continue
    if not any(k in f.replace('\\','/') for k in ('/src/main/','/src/compatibility/','/src/lib.rs','/src/assistant/')): continue
    group='/'.join(pathlib.PurePosixPath(f.replace('\\','/')).parts[:2])
    data=p.read_bytes(); lines=data.count(b'\n')
    groups[group][0]+=1; groups[group][1]+=lines; groups[group][2]+=len(data)
    large.append((lines,f))
print('SOURCE INVENTORY file_count lines bytes',json.dumps(groups,ensure_ascii=False))
print('LARGEST FILES',sorted(large,reverse=True)[:20])
evidence=json.loads((OUT/'apk-evidence.json').read_text(encoding='utf8'))
print('ALL NATIVE compressed/raw MiB')
for e in sorted([x for x in evidence['entries'] if x['name'].startswith('lib/')],key=lambda x:-x['compressed']): print(e['name'],round(e['compressed']/2**20,3),round(e['raw']/2**20,3))
print('ROOT ASSETS')
for e in sorted([x for x in evidence['entries'] if x['name'].startswith('assets/') and x['name'].count('/')==1],key=lambda x:-x['compressed']): print(e['name'],round(e['compressed']/2**20,3))
print('PROFILES',[x for x in evidence['entries'] if 'dexopt/' in x['name'] or 'baseline.prof' in x['name']])
print('RAW_TOTAL',sum(x['raw'] for x in evidence['entries']))
(OUT/'source-inventory.json').write_text(json.dumps({'groups':groups,'largest':sorted(large,reverse=True)[:100]},ensure_ascii=False,indent=2),encoding='utf8')
