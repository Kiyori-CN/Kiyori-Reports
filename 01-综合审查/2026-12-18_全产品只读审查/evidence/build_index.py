"""Build the standalone offline report. Run with project Python -B from Kiyori repository root.
Read only the fixed Git tree and this report directory. No writes to Kiyori.
"""
import csv, re, html, json, io
from collections import Counter, defaultdict
from pathlib import Path
from source import BASE, Tree, read_many
E=Path(__file__).resolve().parent
OUT=E.parent
def dump(path,text):
    path.write_text(text.rstrip()+'\n',encoding='utf-8',newline='\n')
def escaped(value):
    return html.escape(str(value))
def encode(value):
    return json.dumps(value,ensure_ascii=False,separators=(',',':')).replace('<',r'\u003c').replace('>',r'\u003e')
def transform(text):
    tokens={}
    def save(v):
        s='\x1a'+str(len(tokens))+'\x1a'
        tokens[s]=v
        return s
    text=re.sub(r'\x60([^\x60]+)\x60',lambda m:save('<code>'+escaped(m.group(1))+'</code>'),text)
    def link(m):
        url=m.group(2)
        if not url.startswith(('https://','#')):
            rel=OUT/url.split('#')[0]
            assert OUT in rel.resolve().parents and rel.is_file(),str(url)
        return save('<a href="'+escaped(url)+'" target="_blank" rel="noopener noreferrer">'+escaped(m.group(1))+'</a>')
    text=re.sub(r'\[([^\]]+)\]\(([^)\n]+)\)',link,text)
    text=escaped(text)
    text=re.sub(r'\*\*(.+?)\*\*',r'<b>\1</b>',text)
    for k,v in reversed(tokens.items()):text=text.replace(k,v)
    return text
def prose(lines):
    parts=[];i=0
    while i<len(lines):
        line=lines[i].strip();i+=1
        if not line:continue
        if line.startswith(('~~~','\x60\x60\x60')):
            marker=line[:3];pre=[]
            while i<len(lines) and not lines[i].startswith(marker):
                pre.append(lines[i]);i+=1
            assert i<len(lines)
            i+=1;parts+=['<pre>'+escaped('\n'.join(pre))+'</pre>'];continue
        if line.startswith('|'):
            rows=[line]
            while i<len(lines) and lines[i].lstrip().startswith('|'):
                rows.append(lines[i].strip());i+=1
            parts.append('<div class="tablebox"><table>')
            n=None
            for j,row in enumerate(rows):
                cells=[c.strip().replace(r'\|','|') for c in re.split(r'(?<!\\)\|',row.strip()[1:-1])]
                if n is not None:assert len(cells)==n, row
                n=len(cells)
                if j==1 and all(re.fullmatch(r':?-+:?',c) for c in cells):continue
                tag='td' if j else 'th'
                parts.append('<tr>'+''.join('<'+tag+'>'+transform(c)+'</'+tag+'>' for c in cells)+'</tr>')
            parts.append('</table></div>');continue
        if line.startswith('#'):
            level=min(5,len(line)-len(line.lstrip('#'))+1)
            parts.append(f'<h{level}>'+transform(line.lstrip('# '))+f'</h{level}>')
        elif line.startswith('> '):parts.append('<aside>'+transform(line[2:])+'</aside>')
        elif line=='---':parts.append('<hr>')
        else:parts.append('<p>'+transform(line)+'</p>')
    return ''.join(parts)

rx=re.compile(r'^### ([A-Z][A-Z0-9]*-\d{2,3}) · (P[0-3]) · (实测|静态确认|条件风险|设计建议|优化实验) · (.+)$')
field_pattern=re.compile(r'^\*\*(影响|证据|建议|验收|位置)\*\* (.+)$')
refs_pattern=re.compile(r'\x60([^\x60\n]+?):([0-9,-]+)\x60')
groups=json.loads((E/'groups.json').read_text(encoding='utf-8'))
membership={}
for i,(group,note,keys) in enumerate(groups):
    for key in keys.split():
        assert key not in membership,key
        membership[key]=i
refs=defaultdict(set)
chapters=[];issues=[];ids=set()
for p in sorted(OUT.glob('[0-9][0-9]-*.md')):
    if p.name.startswith('00-'):continue
    text=p.read_text(encoding='utf-8')
    assert text.endswith('\n') and '@[' not in text
    lines=text.splitlines();num=p.name[:2]
    assert lines[0].startswith('# '+num),lines[0]
    title=lines[0][4:].strip()
    blocks=[];context=[];i=1;chaptercount=0
    def flush():
        if context:
            chunk=prose(context)
            if chunk:blocks.append({'prose':chunk})
            context.clear()
    while i<len(lines):
        m=rx.match(lines[i]);i+=1
        if not m:
            assert not re.search(r'^### [A-Z]+\-\d+',lines[i-1]),lines[i-1]
            context.append(lines[i-1]);continue
        flush()
        key,pri,evid,heading=m.groups()
        assert key not in ids,key
        ids.add(key);start=i;fields={}
        while i<len(lines):
            f=field_pattern.match(lines[i])
            if not lines[i].strip():i+=1;continue
            if not f:break
            assert f[1] not in fields,key
            fields[f[1]]=f[2];i+=1
        assert list(fields)==['影响','证据','建议','验收','位置'],(key,fields.keys())
        locs=refs_pattern.findall(fields['位置'])
        assert locs,key
        for fn,rg in locs:refs[fn].add(rg)
        cluster=membership.get(key,-1)
        item={'id':key,'chapter':num,'file':p.name,'line':start,'p':pri,'evidence':evid,
              'title':heading,'group':cluster,'fields':fields,'locations':[f'{fn}:{r}' for fn,r in locs]}
        issues.append(item);chaptercount+=1;blocks.append({'key':key})
    flush()
    chapters.append({'n':num,'title':title,'file':p.name,'blocks':blocks,'count':chaptercount})
assert not(set(membership)-ids),set(membership)-ids
t=Tree()
proof={}
for name,txt,h in read_many(sorted(refs)):
    n=len(txt.splitlines())
    segments=0
    for ranges in sorted(refs[name]):
        for r in ranges.split(','):
            lo,hi=int(r.split('-')[0]),int(r.split('-')[-1])
            assert 1<=lo<=hi<=n,(name,lo,hi,n)
            segments+=1
    proof[name]={'blob':h,'lines':n,'ranges':sorted(refs[name]),'segments':segments}
dump(E/'source_index.json',json.dumps({'base':BASE,'paths':proof},ensure_ascii=False,indent=2))
dump(OUT/'issues.json',json.dumps({'base':BASE,'topics':{c['n']:c['title'] for c in chapters},
                              'groups':groups,'items':issues},ensure_ascii=False,indent=2))
b=io.StringIO(newline='')
csvfile=csv.writer(b,lineterminator='\n')
csvfile.writerow(['编号','优先级','证据等级','建议合并审阅','模块','标题','影响','证据','建议','验收','位置','报告','起始行','基线'])
def sanitized(s):
    return "'"+s if isinstance(s,str) and s[:1] in ('=','@','+','-') else s
data={}
for it in issues:
    cluster=it['group']
    csvfile.writerow([sanitized(s) for s in [it['id'],it['p'],it['evidence'],groups[cluster][0] if cluster!=-1 else '',
        next(c['title'] for c in chapters if c['n']==it['chapter']),it['title'],*it['fields'].values(),it['file'],it['line'],BASE]])
    d={k:v for k,v in it.items() if k not in ('locations','fields')}
    d['html']=''.join('<div class="para"><h4>'+k+'</h4><div>'+transform(v)+'</div></div>' for k,v in it['fields'].items())
    data[it['id']]=d
(OUT/'issues.csv').write_bytes(b.getvalue().encode('utf-8-sig'))
stats={'sections':len(chapters),'items':len(issues),'groups':len(groups),'paths':len(proof),
       'segments':sum(t['segments'] for t in proof.values()),'unclassified':len(ids-set(membership)),
       'evidence':Counter(i['evidence'] for i in issues),'priority':Counter(i['p'] for i in issues)}
dataset={'base':BASE,'chapters':chapters,'items':data,'groups':groups,'stats':stats}
template=(E/'index-template.html').read_text(encoding="utf-8")
assert template.count('##DATA##')==1
dump(OUT/'index.html',template.replace('##DATA##',encode(dataset)))
print(json.dumps(stats,ensure_ascii=False))

ov=OUT/'00-Overview.md'
if ov.is_file():
    lines=ov.read_text(encoding='utf-8').splitlines()
    intro=template.split('<div class="shell">')[0].replace('产品与工程审阅</title>','本轮汇总</title>').replace('<a href="overview.html">本轮汇总</a>','<a href="index.html">问题索引</a>')
    intro=intro.replace('</style>','main.overview{width:min(100% - 2rem,65rem);max-width:65rem;margin:auto;padding:clamp(1rem,4vw,3rem) 0 5rem}.overview .prose{max-width:none}.overview td,.overview th{white-space:normal;overflow-wrap:anywhere}.overview h3{font-size:1.4rem;margin-top:2.3rem;border-top:1px solid var(--line);padding-top:1.3rem}.overview tr td:first-child{min-width:3rem}.overview :is(h1,h3,h4){text-wrap:balance}.overview code{word-break:break-all}@media print{main.overview{width:100%;padding:0}tr{break-inside:avoid}}</style>')
    dump(OUT/'overview.html',intro+'<main class="overview"><div class="eyebrow">KIYORI　/　REVIEW SUMMARY</div><h1>'+escaped(lines[0][2:])+'</h1><div class="prose">'+prose(lines[1:])+'</div><a href="#top">回到顶部 ↑</a></main></body></html>')
