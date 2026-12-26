"""Read a fixed Git tree without touching the index, checkout or git configuration."""
import subprocess, os, json, re
from pathlib import Path
from collections import defaultdict
BASE='4ea5240df17ce0beffa384f9dd7a6cbbdc6aee17'
OUT=Path(__file__).resolve().parent
APP='apps/android/src/main/java/com/kiyori/'
os.environ.update(GIT_OPTIONAL_LOCKS='0',GIT_NO_LAZY_FETCH='1')
def git(*args):
    return subprocess.check_output(['git',*args])
def files(rev=BASE):
    return [t.decode('utf8') for t in git('ls-tree','--name-only','-r','-z',rev).split(b'\x00') if t]
def read_many(names, rev=BASE):
    with subprocess.Popen(['git','cat-file','--batch'],stdin=subprocess.PIPE,stdout=subprocess.PIPE) as proc:
        for name in names:
            assert '\n' not in name
            proc.stdin.write((rev+':'+name+'\n').encode('utf8'))
            proc.stdin.flush()
            meta=proc.stdout.readline().split()
            if len(meta)!=3 or meta[1]!=b'blob': raise ValueError((name,meta))
            content=proc.stdout.read(int(meta[2]))
            if proc.stdout.read(1)!=b'\n': raise RuntimeError(name)
            yield name,content.decode('utf-8-sig'),meta[0].decode()
        proc.stdin.close()
        if proc.wait(): raise RuntimeError(proc.returncode)
class Tree:
    def __init__(self):
        self.names=files()
        self.byname=defaultdict(list)
        for n in self.names: self.byname[n.split('/')[-1]].append(n)
    def find(self,key):
        if key in self.names: return key
        key=key.replace('\\','/')
        for ext in ['','.kt','.java','.md','.xml','.py','.rs','.kts']:
            candidates=[p for p in self.byname[key.split('/')[-1]+ext] if p.endswith('/'+key+ext)]
            if len(candidates)==1: return candidates[0]
            if len(candidates)>1:
                main=[p for p in candidates if p.startswith(APP)]
                if len(main)==1: return main[0]
                raise ValueError((key,candidates[:16]))
        raise ValueError(('missing',key))
    def show(self,*queries):
        for query in queries:
            key,_,ranges=query.partition(':')
            try: p=self.find(key)
            except ValueError as e:
                print(e)
                continue
            lines=git('show',BASE+':'+p).decode('utf-8-sig').splitlines()
            print(p,len(lines))
            if ranges.startswith('/'):
                r=re.compile(ranges[1:])
                for i,l in enumerate(lines,1):
                    if r.search(l):print(f'{i} {l.strip()}')
            else:
                for rng in (ranges or ('1-'+str(len(lines)))).split(','):
                    q,_,v=rng.partition('-')
                    for i in range(int(q),1+min(int(v or q),len(lines))):print(f'{i} {lines[i-1].rstrip()}')
