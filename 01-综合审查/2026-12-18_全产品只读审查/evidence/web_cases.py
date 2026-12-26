"""独立纸面模型。只用合成数字和字符串，可由 Python -B 运行。不是产品源码测试。"""
from pathlib import Path
import re, json

def projection_after_plain_filter(s):
    s=s.replace('\r\n','\n')
    for rx,sub in [(r'[ \t]+\n','\n'), (r'\n[ \t]+','\n'), (r'\n{3,}','\n\n')]:
        s=re.sub(rx,sub,s)
    return s.strip()

def derived():
    # ChatViewModel.ts 323-336, 865-872, 955-1029
    old=list(range(1,25))
    new=list(range(77,101))
    merged=[i for i in old if i not in set(new) and i < new[0]]+new
    # ChatViewModel.ts 682-700, 955-990. A load starts, B invalidates its generation.
    page_generation=1
    loading=True
    request_generation=page_generation
    page_generation+=1
    if request_generation==page_generation:
        loading=False
    # chatApi.ts 446-492, cost = cumulative length of combined strings scanned before delimiter.
    f=8*1024*1024
    scan={}
    for k in (1024,4096,16384,65536):
        count=f//k
        scan[str(k)]={'pieces':count,'chars_revisited_including_first_pass':k*count*(count+1)//2}
    samples=['if enabled:\n    save_draft()', '父项\n  - 子项', '第一行  \n第二行', 'name:\n  title: 示例']
    return {
        'status':'analytical model. No app or repository script executed.',
        'commit':'4ea5240df17ce0beffa384f9dd7a6cbbdc6aee17',
        'EXT-09':[dict(before=s,derived=projection_after_plain_filter(s)) for s in samples],
        'page_merge':dict(messages=len(merged),visible_ranges=[[old[0],old[-1]],[new[0],new[-1]]],
                          missing=[i for i in range(1,101) if i not in set(merged)],
                          before_cursor=merged[0],after_cursor=merged[-1]),
        'paging_guard_after_switch':dict(old_request_generation=request_generation,active_generation=page_generation,still_loading=loading),
        'sse_scan_by_chunk_size_for_one_8MiB_unclosed_ascii_frame':scan,
        'cache_illustration_only':{'identical_rejected_turns':5, 'source_MiB':10, 'copies_MiB_before_reconciliation':50},
    }

if __name__=='__main__':
    print(json.dumps(derived(),ensure_ascii=False,indent=2))
