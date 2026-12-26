import hashlib, json, pathlib, struct, zipfile
OUT=pathlib.Path(__file__).parent
e=json.loads((OUT/'apk-evidence.json').read_text(encoding='utf8'));p=pathlib.Path(e['apk'])
with p.open('rb') as f:before=hashlib.file_digest(f,'sha256').hexdigest()
assert before==e['sha256']
gaps=[];local_headers=0;payload=0;descriptors=0
with zipfile.ZipFile(p) as z,p.open('rb') as f:
    entries=sorted(z.infolist(),key=lambda x:x.header_offset)
    previous_end=0;previous_name='[file start]'
    for item in entries:
        if item.header_offset>previous_end:
            gaps.append({'start':previous_end,'end':item.header_offset,'bytes':item.header_offset-previous_end,'after':previous_name,'before':item.filename})
        f.seek(item.header_offset);header=f.read(30)
        assert header[:4]==b'PK\x03\x04'
        fields=struct.unpack('<4s5H3I2H',header)
        header_size=30+fields[-2]+fields[-1];local_headers+=header_size;payload+=item.compress_size
        end=item.header_offset+header_size+item.compress_size
        if item.flag_bits&8:
            f.seek(end);marker=f.read(4)
            # These Android ZIP members use ordinary 32-bit descriptors.
            n=16 if marker==b'PK\x07\x08' else 12
            end+=n;descriptors+=n
        previous_end=end;previous_name=item.filename
    cd=z.start_dir
    f.seek(cd-24);footer=f.read(24);signing=None
    if footer[8:]==b'APK Sig Block 42':
        size=struct.unpack('<Q',footer[:8])[0];start=cd-size-8
        f.seek(start);assert struct.unpack('<Q',f.read(8))[0]==size
        signing={'start':start,'end':cd,'bytes':size+8,'pairs':[]}
        at=start+8
        while at<cd-24:
            f.seek(at);length=struct.unpack('<Q',f.read(8))[0];pairid=struct.unpack('<I',f.read(4))[0]
            signing['pairs'].append({'id':hex(pairid),'bytes':length+8});at+=length+8
        assert at==cd-24
    tail_start=signing['start'] if signing else cd
    if tail_start>previous_end:gaps.append({'start':previous_end,'end':tail_start,'bytes':tail_start-previous_end,'after':previous_name,'before':'[signing block / central directory]'})
    for gap in gaps:
        if gap['bytes']>=65536:
            f.seek(gap['start']);data=f.read(gap['bytes'])
            gap['local_header_magic_count']=data.count(b'PK\x03\x04')
            gap['nonzero_bytes']=sum(x!=0 for x in data)
    result={'apk_sha256':before,'size':p.stat().st_size,'payload_bytes':payload,'local_header_bytes':local_headers,'data_descriptor_bytes':descriptors,'central_directory_and_eocd_bytes':p.stat().st_size-cd,'signing_block':signing,'gap_bytes':sum(x['bytes'] for x in gaps),'gap_count':len(gaps),'largest_gaps':sorted(gaps,key=lambda x:-x['bytes'])[:30]}
with p.open('rb') as f:assert hashlib.file_digest(f,'sha256').hexdigest()==before
assert payload+local_headers+descriptors+result['central_directory_and_eocd_bytes']+(signing['bytes'] if signing else 0)+result['gap_bytes']==p.stat().st_size
(OUT/'zip-layout-evidence.json').write_text(json.dumps(result,ensure_ascii=False,indent=2),encoding='utf8')
print(json.dumps(result,ensure_ascii=False,indent=2))
