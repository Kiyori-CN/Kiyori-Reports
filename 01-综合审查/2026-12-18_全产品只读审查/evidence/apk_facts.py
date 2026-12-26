"""Local archive census. Run with .venv/Scripts/python.exe -B <this-file> at the repo root.
Only reads APKs. Prints one UTF-8 JSON document, does not invoke Android tools or extract files.
"""
from pathlib import Path
from collections import Counter, defaultdict
import sys, io, json, hashlib, zipfile, struct, datetime, re

def fingerprint(fp):
    fp.seek(0)
    return hashlib.file_digest(fp,'sha256').hexdigest()

def dex_counts(buf, groups):
    if buf[:4]!=b'dex\n' or buf[4:7] not in (b'035', b'037', b'038', b'039', b'040'):
        raise ValueError(buf[:8])
    def u(p):
        return struct.unpack_from('<I',buf,p)[0]
    def leb(p):
        val=0
        for k in range(5):
            b=buf[p]
            p+=1
            val |= ((b&127) << (7*k))
            if b<128: return val,p
        raise ValueError("bad length")
    seen=set()
    for i in range(u(96)):
        cd=u(100)+32*i
        so=u(u(60)+4*u(u(68)+4*u(cd)))
        _,start=leb(so)
        cls=buf[start:buf.index(0,start)].decode('utf8','replace').strip('L;')
        parts=cls.split('/')[:-1] or ['(root)']
        entry=groups['.'.join(parts[:3])]
        entry['types']+=1
        p=u(cd+24)
        if not p: continue
        a,p=leb(p)
        b,p=leb(p)
        c,p=leb(p)
        d,p=leb(p)
        for j in range((a+b)*2):
            _,p=leb(p)
        for j in range(c+d):
            _,p=leb(p)
            _,p=leb(p)
            code,p=leb(p)
            entry['methods']+=1
            if code and code not in seen:
                seen.add(code)
                entry['insnBytes']+=2*u(code+12)
    return u(96)

def bucket(n):
    if re.fullmatch(r'classes\d*\.dex',n): return 'dex'
    if n.startswith(('lib/','assets/','res/')): return n.split('/')[0]
    if n=='resources.arsc': return n
    return 'other'

def inspect(p):
    before=p.stat()
    parts=defaultdict(Counter)
    gaps=[]
    dex=defaultdict(Counter)
    entries=[]
    nested={}
    candidates=defaultdict(list)
    with p.open('rb') as f, zipfile.ZipFile(f) as z:
        h=fingerprint(f)
        fs=sorted(z.infolist(),key=lambda t:t.header_offset)
        assert len(fs)==len({o.filename for o in fs})
        off=0
        local=0
        for i in fs:
            assert not i.flag_bits & 8 and i.header_offset>=off
            if i.header_offset>off:
                f.seek(off)
                gap=f.read(i.header_offset-off)
                pos=0
                headers=0
                while pos+30<=len(gap) and gap[pos:pos+4]==b'PK\x03\x04':
                    method=struct.unpack_from('<H',gap,pos+8)[0]
                    payload,raw,name,x=struct.unpack_from('<IIHH',gap,pos+18)
                    if method or payload or raw or name: break
                    pos+=30+x
                    headers+=1
                gaps.append(dict(at=off,size=len(gap),zeros=gap.count(0),emptyHeaders=headers,unclassified=len(gap)-pos,following=i.filename))
            f.seek(i.header_offset)
            header=f.read(30)
            assert header[:4]==b'PK\x03\x04'
            ln=30+sum(struct.unpack_from('<HH',header,26))
            off=i.header_offset+ln+i.compress_size
            local+=ln
            b=bucket(i.filename)
            parts[b].update(entries=1,stored=i.compress_size,raw=i.file_size,localHeaders=ln)
            row=dict(name=i.filename,stored=i.compress_size,raw=i.file_size,method=i.compress_type)
            if b=='dex':
                row['classes']=dex_counts(z.read(i),dex)
            if i.filename in ['assets/packages/apktool.toolpkg','assets/subpack/windows.zip','assets/desktop.apk','assets/template/webview_shell.apk']:
                with zipfile.ZipFile(io.BytesIO(z.read(i))) as inner:
                    nested[i.filename]={t.filename:t.compress_size for t in sorted(inner.infolist(),key=lambda t:-t.compress_size)[:10]}
            candidates[(i.CRC,i.file_size)].append(i)
            entries.append(row)
        dupes=defaultdict(list)
        for group in candidates.values():
            if len(group)<2: continue
            for obj in group:
                dupes[hashlib.sha256(z.read(obj)).hexdigest()].append(obj)
        redundant=[]
        for k,v in dupes.items():
            if len(v)>1:
                redundant.append(dict(files=len(v),sample=[o.filename for o in v[:3]],sha256=k,upperStored=sum(o.compress_size for o in v)-min(o.compress_size for o in v)))
        f.seek(z.start_dir-24)
        sigLength,tag=struct.unpack('<Q16s',f.read(24))
        assert tag==b'APK Sig Block 42' and sigLength+8==z.start_dir-off
        payload=sum(t['stored'] for t in entries)
        central=before.st_size-z.start_dir
        hole=sum(t['size'] for t in gaps)
        assert before.st_size==payload+local+central+hole+sigLength+8
        assert h==fingerprint(f)
    assert (before.st_size,before.st_mtime_ns)==(p.stat().st_size,p.stat().st_mtime_ns)
    data=dict(filename=p.name,bytes=before.st_size,sha256=h,mtime=datetime.datetime.fromtimestamp(before.st_mtime).astimezone().isoformat(),
        groups=parts,payload=payload,local=local,centralAndEnd=central,signingBlock=sigLength+8,gaps=hole,gapDetails=gaps,
        duplicatesExtraBytes=sum(v['upperStored'] for v in redundant),duplicateGroups=len(redundant),
        duplicates=sorted(redundant,key=lambda v:-v['upperStored'])[:25],nested=nested,
        dexByPackage=dict(sorted(dex.items(),key=lambda t:-t[1]['insnBytes'])),topEntries=sorted(entries,key=lambda v:-v['stored'])[:160])
    meta=p.parent/'build-info.json'
    digest=p.with_name(p.name+'.sha256')
    if meta.exists():
        m=json.loads(meta.read_text(encoding='utf-8-sig'))
        data['sidecar']={k:m[k] for k in ['bytes','sha256','exportedAtUtc']}
        data['sidecar'].update(gitHead=m['git']['head'],matchesCurrent=h==m['sha256'] and before.st_size==m['bytes'])
    if digest.exists():
        data['shaFile']=digest.read_text(encoding='utf-8-sig').split()[0]
    return data

if __name__=='__main__':
    sys.stdout.reconfigure(encoding='utf-8')
    print(json.dumps([inspect(Path('build/android/app/outputs/apk')/k/f'app-{k}.apk') for k in ('debug','nightly')],ensure_ascii=False,indent=2))
