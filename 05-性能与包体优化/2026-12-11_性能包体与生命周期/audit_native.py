import collections, hashlib, json, pathlib, struct, zipfile
OUT=pathlib.Path(__file__).parent
e=json.loads((OUT/'apk-evidence.json').read_text(encoding='utf8'))
native=[]; same=collections.defaultdict(list)
with zipfile.ZipFile(e['apk']) as z:
    for item in e['entries']:
        if not item['name'].startswith('lib/'):continue
        d=z.read(item['name']); same[hashlib.sha256(d).hexdigest()].append(item['name'])
        endian='<' if d[5]==1 else '>'; u=lambda fmt,off:struct.unpack_from(endian+fmt,d,off)
        off=u('Q',40)[0]; ent,num,names=u('HHH',58)
        sections=[u('IIQQQQIIQQ',off+i*ent) for i in range(num)] if off else []
        needed=[]
        for s in sections:
            if s[1]!=6: continue
            strings=sections[s[6]]; ds=d[strings[4]:strings[4]+strings[5]]
            for at in range(s[4],s[4]+s[5],16):
                tag,val=u('qQ',at)
                if tag==1: needed.append(ds[val:].split(b'\0',1)[0].decode('utf8'))
        phoff=u('Q',32)[0]; phents,phnum=u('HH',54); alignment=[]
        for i in range(phnum):
            p=u('IIQQQQQQ',phoff+i*phents)
            if p[0]==1:alignment.append(p[7])
        native.append({**item,'needed':needed,'min_load_alignment':min(alignment) if alignment else None})
(OUT/'native-evidence.json').write_text(json.dumps(native,indent=2),encoding='utf8')
print('DUPLICATE_NATIVE', [v for v in same.values() if len(v)>1])
print('LOW_ALIGNMENT',[x['name'] for x in native if x['min_load_alignment'] is not None and x['min_load_alignment']<16384])
for n in ('libmpv.so','libplayer.so','libavcodec.so','libmpcodec.so','liblo-native-code.so','libMNNWrapper.so','libsherpa-mnn-jni.so'):
    x=next(x for x in native if x['name'].endswith('/'+n));print(n,x['needed'])
print('TOTAL_APK_MiB',e['size']/2**20,'EXTRACTED_NATIVE_MiB',sum(x['raw'] for x in native)/2**20)
