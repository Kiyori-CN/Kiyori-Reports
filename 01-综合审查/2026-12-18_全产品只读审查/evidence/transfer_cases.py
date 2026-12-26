"""Independent dry model for the normal same-type move path. No test files, source calls, or I/O beyond writing this report's JSON.
This deliberately models successful snapshots/renames and the per-kind "apply to following" choice.
Only normal names, one effective directory, no aliases or links. See 10-Transfers.md for omissions.
"""
import json
from pathlib import Path

def simulate(sources, preexisting, action="replace", apply=True):
    contents={s:"source "+str(i+1) for i,s in enumerate(sources)}
    contents.update({p:"old destination" for p in preexisting})
    events=[]
    auto=None
    for s in sources:
        basename=s.rsplit("/",1)[1]
        dest="D/"+basename
        if s==dest:
            events.append(dict(source=s,dest=dest,status="same path, move rejected",actual=contents.get(s)))
            continue
        if s not in contents:
            events.append(dict(source=s,dest=dest,status="source missing"))
            continue
        choice=None
        prior=contents.get(dest)
        via=None
        if prior is not None:
            choice=auto or action
            via="prior instruction" if auto else "dialog"
            if apply:auto=choice
            if choice=="skip":
                events.append(dict(source=s,dest=dest,status="skipped",via=via))
                continue
            if choice=="both":
                base,ext=basename.rsplit(".",1)
                n=1
                while dest in contents:
                    suffix=" (副本)" if n==1 else f" (副本 {n})"
                    dest="D/"+base+suffix+"."+ext
                    n+=1
                prior=None
        contents[dest]=contents.pop(s)
        events.append(dict(source=s,dest=dest,status="completed",written=contents[dest],overwrote=prior,choice=choice,via=via))
    return dict(input=sources, initially_at_target=preexisting, choice=action, apply=apply, events=events, final=contents,
                absent_source_contents=[i+1 for i in range(len(sources)) if "source "+str(i+1) not in contents.values()])

pair=["A/x.jpg","B/x.jpg"]
cases={
    "batch_collision":simulate(pair,["D/x.jpg"]),
    "selected_source_is_another_destination":simulate(["A/x.jpg","D/x.jpg"],[]),
    "three_into_empty_directory":simulate(pair+["C/x.jpg"],[]),
    "keep_both":simulate(pair,["D/x.jpg"],"both"),
    "keep_both_hits_future_selected_source":simulate(["A/x.jpg","D/x (副本).jpg"],["D/x.jpg"],"both"),
}
assert cases["batch_collision"]["absent_source_contents"]==[1]
assert cases["selected_source_is_another_destination"]["absent_source_contents"]==[2]
assert cases["three_into_empty_directory"]["absent_source_contents"]==[1,2]
assert cases["keep_both"]["absent_source_contents"]==[]
assert cases["keep_both_hits_future_selected_source"]["absent_source_contents"]==[]
p=Path(__file__).with_name("transfer_cases.json")
p.write_text(json.dumps(cases,indent=2,ensure_ascii=False)+"\n",encoding="utf-8",newline="\n")
print("Independent branch examples:",len(cases))
