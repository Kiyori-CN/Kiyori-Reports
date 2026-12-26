import csv, hashlib, html, json, pathlib, re, subprocess, zipfile
from datetime import datetime, timedelta, timezone

OUT=pathlib.Path(__file__).parent
ROOT=pathlib.Path('D:/10_Project/Kiyori')
NAME='Kiyori-performance-size-audit-2026-12-11'
source=OUT/(NAME+'.txt')
raw=source.read_text(encoding='utf8')
lines=raw.splitlines()
evidence=json.loads((OUT/'apk-evidence.json').read_text(encoding='utf8'))

def inline(s):
    s=html.escape(s)
    s=re.sub(r'\[([^\]]+)\]\((https://[^)]+)\)',r'<a href="\2" target="_blank" rel="noreferrer">\1</a>',s)
    s=re.sub(r'`([^`]+)`',r'<code>\1</code>',s)
    return s

body=[]; toc=[]; headings=[]; tables=[]; block=[]; i=0
def flush():
    if block:
        body.append('<p>'+inline(' '.join(block))+'</p>');block.clear()
while i<len(lines):
    s=lines[i]
    if not s.strip(): flush();i+=1;continue
    if s.startswith('```'):
        flush(); language=s[3:].strip(); i+=1; code=[]
        while i<len(lines) and not lines[i].startswith('```'):code.append(lines[i]);i+=1
        assert i<len(lines),'Unclosed fence'
        body.append('<pre data-language="'+html.escape(language)+'"><code>'+html.escape('\n'.join(code))+'</code></pre>');i+=1;continue
    m=re.match(r'^(#{1,6})\s+(.+)',s)
    if m:
        flush();level=len(m[1]);title=m[2];anchor='section-'+str(len(headings)+1);headings.append((level,title,anchor))
        body.append(f'<h{level} id="{anchor}">{inline(title)}</h{level}>')
        if level in (2,3):toc.append(f'<a class="depth-{level}" href="#{anchor}">{inline(title)}</a>')
        i+=1;continue
    if s.startswith('|'):
        flush();rows=[]
        while i<len(lines) and lines[i].startswith('|'):
            rows.append([x.strip() for x in lines[i].strip().strip('|').split('|')]);i+=1
        n=len(rows[0]);assert all(len(x)==n for x in rows),('Bad table',rows)
        assert all(re.fullmatch(r':?-+:?',x) for x in rows[1]),('Missing separator',rows[1])
        tables.append(rows)
        body.append('<div class="table-scroll"><table><thead><tr>'+''.join('<th>'+inline(x)+'</th>' for x in rows[0])+'</tr></thead><tbody>'+''.join('<tr>'+''.join('<td>'+inline(x)+'</td>' for x in row)+'</tr>' for row in rows[2:])+'</tbody></table></div>');continue
    if re.match(r'^(?:- |\d+\. )',s):
        flush();items=[];ordered=bool(re.match(r'^\d+\.',s))
        while i<len(lines) and (bool(re.match(r'^\d+\. ',lines[i])) if ordered else lines[i].startswith('- ')):
            items.append(re.sub(r'^(?:- |\d+\. )','',lines[i]));i+=1
        tag='ol' if ordered else 'ul';body.append(f'<{tag}>'+''.join('<li>'+inline(x)+'</li>' for x in items)+f'</{tag}>');continue
    block.append(s);i+=1
flush()

groups=evidence['groups'];entries=evidence['entries']
lookup=lambda name:next(x['compressed'] for x in entries if x['name']==name)
chart=[('原生库',groups['native'][0]),('DEX',groups['DEX'][0]),('内置STT模型',groups['assets/models'][0]),('Ubuntu rootfs',lookup('assets/ubuntu-resolute-arm64-kiyori-v1.tar.xz')),('apktool工具包',lookup('assets/packages/apktool.toolpkg')),('Windows与Android shell模板',lookup('assets/subpack/windows.zip')+lookup('assets/template/webview_shell.apk'))]
layout=json.loads((OUT/'zip-layout-evidence.json').read_text(encoding='utf8'))
assert layout['apk_sha256']==evidence['sha256']
chart.append(('ZIP未引用空闲区',layout['gap_bytes']))
chart.append(('其余内容及ZIP开销',evidence['size']-sum(x[1] for x in chart)))
bars=''.join('<div class="bar-row"><span>'+html.escape(label)+'</span><div class="track"><div class="fill" style="width:'+str(value/evidence['size']*100)+'%"></div></div><b>'+f'{value/2**20:.2f} MiB'+'</b><small>'+f'{value/evidence["size"]*100:.1f}%'+'</small></div>' for label,value in chart)
# The client locks this report to contemporary Asia/Shanghai (UTC+08:00).
# Use its explicit current offset; do not install dependencies in a read-only audit.
now=datetime.now(timezone(timedelta(hours=8), 'Asia/Shanghai')).isoformat(timespec='seconds')
css='''
:root{color-scheme:light;--ink:#17243b;--muted:#64728b;--line:#dce3ee;--accent:#3158b7;--panel:#f3f6fc}
*{box-sizing:border-box}html{scroll-behavior:smooth}body{margin:0;color:var(--ink);background:#f7f9fc;font:15px/1.85 "Segoe UI","Microsoft YaHei",sans-serif}
header{padding:38px max(5vw,24px);background:#182d54;color:#fff}header .eyebrow{font-size:12px;letter-spacing:2px;color:#c1d6ff}header h1{font-size:30px;margin:12px 0}header p{color:#d3dff4;max-width:1100px;margin:8px 0}.badges{display:flex;flex-wrap:wrap;gap:9px;margin-top:20px}.badges span{border:1px solid #7593c0;border-radius:7px;padding:5px 12px;font-size:13px}
.layout{display:grid;grid-template-columns:265px minmax(0,1fr);max-width:1630px;margin:auto;gap:30px;padding:28px 30px}nav{position:sticky;top:12px;max-height:96vh;overflow:auto;align-self:start;padding:16px 12px;background:white;border:1px solid var(--line);border-radius:10px}nav strong{display:block;padding:0 8px 10px}nav a{display:block;color:var(--muted);text-decoration:none;padding:4px 8px;font-size:13px;line-height:1.55}nav a:hover{color:var(--accent);background:var(--panel)}nav .depth-3{padding-left:20px;font-size:12px}
main{min-width:0;background:white;border:1px solid var(--line);border-radius:10px;padding:30px 38px}main>h1{font-size:27px;margin-top:0}h2{margin:48px 0 20px;font-size:24px;line-height:1.5;border-bottom:2px solid var(--line);padding-bottom:12px;scroll-margin-top:18px}h3{font-size:19px;margin:29px 0 14px;line-height:1.6;scroll-margin-top:18px}p{margin:14px 0;overflow-wrap:anywhere}li{margin:7px 0;overflow-wrap:anywhere}a{color:var(--accent)}.table-scroll{overflow-x:auto;margin:20px 0;border:1px solid var(--line);border-radius:7px}table{border-collapse:collapse;width:100%;min-width:660px;font-size:13px;line-height:1.7}th{background:#eaf0fa;font-weight:600;text-align:left}td,th{padding:11px 13px;border-bottom:1px solid var(--line);vertical-align:top;overflow-wrap:anywhere}tbody tr:nth-child(even){background:#f9fbfe}pre{background:#14243e;color:#f1f5ff;overflow:auto;border-radius:8px;padding:18px;line-height:1.65}code{font-family:Consolas,monospace;background:#edf2fa;border-radius:3px;padding:1px 3px}pre code{background:none;padding:0}.snapshot{background:var(--panel);border:1px solid var(--line);border-radius:9px;padding:20px 22px;margin-bottom:30px}.snapshot h2{font-size:20px;margin:0 0 18px;border:0;padding:0}.bar-row{display:grid;grid-template-columns:190px minmax(80px,1fr) 105px 46px;gap:10px;align-items:center;margin:9px 0;font-size:12px}.track{height:14px;background:#e0e7f3;border-radius:4px;overflow:hidden}.fill{height:100%;background:#4c70c7;border-radius:4px}.bar-row b{text-align:right;font-variant-numeric:tabular-nums}.bar-row small{text-align:right;color:var(--muted)}.note{font-size:12px;color:var(--muted)}footer{padding:20px;text-align:center;color:var(--muted);font-size:12px}
@media(max-width:1000px){.layout{grid-template-columns:1fr;padding:18px;gap:14px}nav{position:static;max-height:260px}main{padding:22px}header h1{font-size:25px}.bar-row{grid-template-columns:135px minmax(50px,1fr) 95px 40px}}
@media print{body{background:white;font-size:10pt}nav,header,.snapshot{display:none}.layout{display:block;padding:0;max-width:none}main{border:0;padding:0}h2{page-break-after:avoid}h3{page-break-after:avoid}table{min-width:0;font-size:8pt}tr{break-inside:avoid}a{color:inherit;text-decoration:none}pre{white-space:pre-wrap;color:black;background:#eee}}
'''
document='<!doctype html><html lang="zh-CN"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><meta name="color-scheme" content="light"><title>Kiyori 性能、包体与生命周期审计</title><style>'+css+'</style></head><body><header><div class="eyebrow">KIYORI · READ-ONLY SOURCE & APK AUDIT</div><h1>性能、安装包瘦身与生命周期审计</h1><p>供 Gemini 后续复核与实施参考 · 2026-12-11 · Asia/Shanghai</p><div class="badges"><span>现有 APK 669.356 MiB</span><span>前三项按需交付潜力 202.592 MiB</span><span>6 组缺陷路径 · 10 组性能方向</span><span>未修改仓库 · 未运行设备测试</span></div></header><div class="layout"><nav><strong>报告目录</strong>'+''.join(toc)+'</nav><main><section class="snapshot"><h2>现有 APK 压缩组成</h2>'+bars+'<p class="note">占比以 701,870,924 字节的实际 APK 为分母；这是包体组成，不是内存占用。候选收益需要重新构建验证。</p></section>'+''.join(body)+'</main></div><footer>本地离线报告 · 无外部脚本或字体请求 · 生成于 '+html.escape(now)+'</footer></body></html>'
(OUT/(NAME+'.html')).write_text(document,encoding='utf8',newline='\n')

with (OUT/'apk-components.csv').open('w',encoding='utf-8-sig',newline='') as f:
    w=csv.writer(f);w.writerow(['category','compressed_bytes','raw_bytes','entries','compressed_MiB','raw_MiB'])
    for name,(compressed,unpacked,count) in sorted(groups.items(),key=lambda x:-x[1][0]):w.writerow([name,compressed,unpacked,count,f'{compressed/2**20:.6f}',f'{unpacked/2**20:.6f}'])
with (OUT/'tool-lifecycles.csv').open('w',encoding='utf-8-sig',newline='') as f:
    w=csv.writer(f)
    lifecycle=next(t for t in tables if t[0][0]=='工具/模块')
    w.writerows([lifecycle[0]]+lifecycle[2:])
with (OUT/'findings.csv').open('w',encoding='utf-8-sig',newline='') as f:
    w=csv.writer(f);w.writerow(['id','priority','title'])
    for level,title,_ in headings:
        m=re.match(r'([DO]\d+) / ([^：]+)：(.+)',title)
        if m:w.writerow(m.groups())

fullpaths=[]
for table in tables:
    for row in table[2:]:
        for cell in row:
            fullpaths.extend(re.findall(r'(?:apps|crates|libraries|tools|ci|buildSrc|docs)/[A-Za-z0-9_./-]+\.(?:kts|kt|py|rs|pro|json|md|toml)(?![A-Za-z])',cell))
missing=sorted({p for p in fullpaths if not (ROOT/p).is_file()})
assert not missing,missing
assert len([x for x in headings if x[0]==1])==1
assert len([x for x in headings if re.match(r'D\d+ / ',x[1])])==6
assert len([x for x in headings if re.match(r'O\d+ / ',x[1])])==10
head=subprocess.check_output(['git','rev-parse','HEAD'],cwd=ROOT,text=True).strip()
status=subprocess.check_output(['git','status','--short','--branch'],cwd=ROOT,text=True)
initial=json.loads((OUT/'apk-evidence-initial.json').read_text(encoding='utf8'))
check={'created_at':now,'source_characters':len(raw),'source_lines':len(lines),'head_at_report':head,'git_status_at_report':status,'head_at_apk_audit':evidence['head'],'initial_apk_audit_head':initial['head'],'initial_apk_sha256':initial['sha256'],'apk_sha256':evidence['sha256'],'tables':len(tables),'headings':len(headings),'lifecycle_rows':len(lifecycle)-2,'full_source_paths_checked':len(set(fullpaths)),'missing_source_paths':missing,'note':'Source and artifact analysis only. No build, installation or device benchmark performed. External APK update was detected; final APK was fully reparsed.'}
(OUT/'report-validation.json').write_text(json.dumps(check,ensure_ascii=False,indent=2),encoding='utf8')
print(json.dumps(check,ensure_ascii=False,indent=2))
