"""A pure synthetic model of the display / retention candidates. No backup or directory reads. No product execution."""
import json
from pathlib import Path

def sample(home,name,when,content):
    assert name.startswith(("room_db_backup_","room_db_manual_backup_")) and name.endswith(".zip")
    return {"home":home,"name":name,"time":when,"contents":content}

def choose(rows,n):
    listing={}
    retained={}
    for item in rows: # new layout then legacy. All times unique in these fixtures.
        k=item["name"]
        listing.setdefault(k,item)
        if k not in retained or item["time"]>retained[k]["time"]:retained[k]=item
    visible=sorted(listing.values(),key=lambda x:-x["time"])
    kept=sorted(retained.values(),key=lambda x:-x["time"])[:n]
    return dict(before=rows,displayed_before=visible,limit=n,kept=kept,remove_candidates=[r for r in rows if r not in kept])

d="room_db_backup_2026-11-28.zip"
one=choose([sample("new",d,1,"A"),sample("legacy",d,2,"B")],10)
two=choose([sample("new","room_db_manual_backup_2026-12-13_08-00-00.zip",2,"manual"),
            sample("new","room_db_backup_2026-12-14.zip",3,"daily")],1)
three=choose([sample("new",d,10,"just generated"),sample("legacy","room_db_backup_2026-11-27.zip",20,"modified later")],1)
assert one["displayed_before"][0]["contents"]=="A" and one["kept"][0]["contents"]=="B"
assert two["remove_candidates"][0]["contents"]=="manual"
assert three["remove_candidates"][0]["contents"]=="just generated"
data={"same_name":one,"shared_limit":two,"future_timestamp":three}
Path(__file__).with_name("backup_policy_cases.json").write_text(json.dumps(data,indent=2,ensure_ascii=False)+"\n",encoding="utf-8",newline="\n")
print("Synthetic, no real backup access:",len(data))
