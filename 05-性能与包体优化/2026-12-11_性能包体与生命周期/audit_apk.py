import collections, hashlib, io, json, pathlib, struct, subprocess, zipfile

ROOT = pathlib.Path('D:/10_Project/Kiyori')
OUT = pathlib.Path(__file__).parent
APK = ROOT / 'build/android/app/outputs/apk/debug/app-debug.apk'
before_stat = APK.stat()
with APK.open('rb') as baseline_stream:
    before_hash = hashlib.file_digest(baseline_stream, 'sha256').hexdigest()

def elf_sections(data):
    if data[:4] != b'\x7fELF' or data[4] != 2:
        return {}
    endian = '<' if data[5] == 1 else '>'
    off = struct.unpack_from(endian+'Q', data, 40)[0]
    size, count, names = struct.unpack_from(endian+'HHH', data, 58)
    if not off or not count:
        return {}
    sections = [struct.unpack_from(endian+'IIQQQQIIQQ', data, off+i*size) for i in range(count)]
    table = sections[names]
    strings = data[table[4]:table[4]+table[5]]
    result = {}
    for s in sections:
        name = strings[s[0]:].split(b'\0',1)[0].decode('utf8','replace')
        if name.startswith(('.debug','.zdebug')) or name in ('.symtab','.strtab','.text','.rodata'):
            result[name] = s[5]
    return result

def dex_summary(data):
    u = lambda at: struct.unpack_from('<I', data, at)[0]
    nstrings, offstrings, ntypes, offtypes = u(56),u(60),u(64),u(68)
    nclasses, offclasses = u(96),u(100)
    def string_at(idx):
        at=u(offstrings+idx*4)
        while data[at]&128: at+=1
        at+=1
        return data[at:data.index(b'\0',at)].decode('utf8','replace')
    groups=collections.Counter()
    for i in range(nclasses):
        idx=u(offclasses+i*32)
        desc=string_at(u(offtypes+idx*4))
        parts=desc.lstrip('L').rstrip(';').split('/')
        groups['/'.join(parts[:min(3,len(parts)-1)])]+=1
    return {'classes':nclasses,'method_ids':u(88),'field_ids':u(80),'strings':nstrings,'packages':groups}

entries=[]; groups=collections.defaultdict(lambda: [0,0,0]); elfs={}; dex={}; nested={}
with zipfile.ZipFile(APK) as z:
    for e in z.infolist():
        name=e.filename
        group=('DEX' if name.endswith('.dex') else 'native' if name.startswith('lib/') else 'assets/'+(name.split('/')[1] if '/' in name[7:] else '[root]') if name.startswith('assets/') else 'res' if name.startswith('res/') else name if '/' not in name else name.split('/')[0])
        groups[group][0]+=e.compress_size; groups[group][1]+=e.file_size; groups[group][2]+=1
        entries.append({'name':name,'compressed':e.compress_size,'raw':e.file_size,'method':e.compress_type})
        if name.startswith('lib/') and name.endswith('.so'):
            elfs[name]=elf_sections(z.read(e))
        if name.endswith('.dex'):
            dex[name]=dex_summary(z.read(e))
        if name.startswith('assets/') and name.endswith(('.apk','.zip','.jar')) and e.file_size>1024*1024:
            try:
                with zipfile.ZipFile(io.BytesIO(z.read(e))) as inner:
                    nested[name]={'entries':len(inner.infolist()),'raw_total':sum(x.file_size for x in inner.infolist()),'top':[{'name':x.filename,'raw':x.file_size,'compressed':x.compress_size} for x in sorted(inner.infolist(),key=lambda x:x.file_size,reverse=True)[:12]]}
            except zipfile.BadZipFile: pass
with APK.open('rb') as final_stream:
    final_hash=hashlib.file_digest(final_stream,'sha256').hexdigest()
assert before_hash==final_hash and before_stat.st_size==APK.stat().st_size and before_stat.st_mtime_ns==APK.stat().st_mtime_ns, 'APK changed while parsing'
info={'apk':str(APK),'size':APK.stat().st_size,'mtime':APK.stat().st_mtime,'sha256':final_hash,'stable_during_parse':True,'head':subprocess.check_output(['git','rev-parse','HEAD'],cwd=ROOT,text=True).strip(),'groups':dict(groups),'entries':entries,'elf_sections':elfs,'dex':dex,'nested':nested}
(OUT/'apk-evidence.json').write_text(json.dumps(info,ensure_ascii=False,indent=2),encoding='utf8')
if not (OUT/'baseline-status.txt').exists():
    (OUT/'baseline-status.txt').write_text(subprocess.check_output(['git','status','--porcelain=v1','-uall'],cwd=ROOT,text=True),encoding='utf8')
print('APK',info['size'],info['sha256'])
print('GROUPS compressed_MiB raw_MiB count')
for name,(comp,raw,count) in sorted(groups.items(),key=lambda x:-x[1][0]): print(name,round(comp/2**20,3),round(raw/2**20,3),count)
print('TOP 45 ENTRIES compressed_MiB raw_MiB method')
for e in sorted(entries,key=lambda x:-x['compressed'])[:45]: print(e['name'],round(e['compressed']/2**20,3),round(e['raw']/2**20,3),e['method'])
print('DEX totals', {k:sum(x[k] for x in dex.values()) for k in ('classes','method_ids','field_ids','strings')})
pkgs=collections.Counter()
for x in dex.values(): pkgs.update(x['packages'])
print('DEX packages',pkgs.most_common(35))
print('ELF debug/symbol sections', {k:{s:n for s,n in v.items() if s.startswith(('.debug','.zdebug')) or s in ('.symtab','.strtab')} for k,v in elfs.items() if any(s.startswith(('.debug','.zdebug')) or s=='.symtab' for s in v)})
print('NESTED',json.dumps(nested,ensure_ascii=False))
