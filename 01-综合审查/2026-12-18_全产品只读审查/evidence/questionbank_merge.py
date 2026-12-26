"""Focused reproduction with the baseline's SQLite table definitions and bulk merge SQL.
Both databases are solely in memory. Unrelated FTS, UI, schema setup and optional tables are outside this example.
"""
import json,sqlite3
from pathlib import Path
from source import BASE, Tree, read_many
_,src,_=next(iter(read_many([Tree().find('QuestionBankDatabase')])))
lines=src.splitlines()
def block(a,b):return '\n'.join(lines[a-1:b]).split('"""')[1]
def case(mode):
    db=sqlite3.connect(':memory:')
    db.execute("PRAGMA foreign_keys=ON")
    db.execute("ATTACH DATABASE ':memory:' AS ext")
    for ns in ('main','ext'):
        for i,j in [(131,140),(141,153),(154,164),(165,179),(180,187),(188,200),(214,223),(224,230)]:
            db.execute(block(i,j).replace('IF NOT EXISTS ','IF NOT EXISTS '+ns+'.'))
    def add(ns,q,c,path,row,n):
        db.execute(f"INSERT OR IGNORE INTO {ns}.source_files(source_file_id,run_id,relative_path,extension,sha256,size_bytes) VALUES (1,'r',?,'.csv','synthetic',1)",(path,))
        db.execute(f"INSERT OR IGNORE INTO {ns}.collections(collection_id,source_file_id,relative_path,extension) VALUES (?,1,?,'.csv')",(c,path))
        db.execute(f"INSERT INTO {ns}.questions(question_id,fingerprint,canonical_type,stem,normalized_stem,canonical_version_id) VALUES (?,?,'choice',?,?,?)",(q,q,q,q,'v'+q))
        db.execute(f"INSERT INTO {ns}.question_versions(version_id,question_id,stem,options_json) VALUES (?,?,?,'[]')",('v'+q,q,q))
        db.execute(f"INSERT INTO {ns}.question_occurrences(occurrence_id,question_id,version_id,source_file_id,sheet_name,row_number,position) VALUES (?,?,?,1,'sheet',?,?)",(n,q,'v'+q,row,n))
        db.execute(f"INSERT INTO {ns}.collection_questions VALUES (?,?,?,?)",(c,n,q,n))
    add('main','A','old','a.csv',1,1)
    if mode=='reuse_deleted_id':
        add('main','retired','old','a.csv',2,2)
        db.execute("DELETE FROM main.questions WHERE question_id='retired'")
        add('ext','B','new','b.csv',1,1)
    elif mode=='identical':
        add('ext','A','old','a.csv',1,1)
    elif mode=='changed_row':
        add('ext','B','new','a.csv',1,1)
    elif mode=='added_row':
        add('ext','A','old','a.csv',1,1)
        add('ext','B','old','a.csv',2,2)
    elif mode=='new_file':
        add('ext','B','new','b.csv',1,1)
    def scalar(q):return db.execute(q).fetchone()[0]
    sf=scalar(lines[3899].split('"')[1])
    occ=scalar(lines[3900].split('"')[1])
    max_assigned=scalar("SELECT seq FROM main.sqlite_sequence WHERE name='question_occurrences'")
    for line in lines[3922:3926]:
        db.execute(line.split('"')[1])
    for i,j,args in [(3929,3936,(sf,'new-run')),(3940,3943,()),(3946,3952,()),(3955,3963,()),
                     (3967,3975,()),(3978,3981,()),(3984,3991,()),(4009,4016,(occ,)),(4020,4025,(occ,occ))]:
        db.execute(block(i,j),args)
    assert not db.execute('PRAGMA main.foreign_key_check').fetchall()
    result=dict(previous_max_assigned=max_assigned,offset=occ,
                questions=[r[0] for r in db.execute('SELECT question_id FROM main.questions ORDER BY 1')],
                occurrences=db.execute('SELECT occurrence_id,question_id FROM main.question_occurrences ORDER BY 1').fetchall(),
                in_collections=[r[0] for r in db.execute('SELECT question_id FROM main.collection_questions ORDER BY 1')])
    db.close()
    return result
cases={m:case(m) for m in ['identical','new_file','added_row','changed_row','reuse_deleted_id']}
assert cases['identical']['in_collections']==['A']
assert cases['new_file']['in_collections']==['A','B']
assert cases['added_row']['questions']==['A','B'] and cases['added_row']['in_collections']==['A']
assert len(cases['added_row']['occurrences'])==2
assert len(cases['changed_row']['occurrences'])==1 and cases['changed_row']['questions']==['A','B']
assert cases['reuse_deleted_id']['occurrences'][-1]==(2,'B') and cases['reuse_deleted_id']['previous_max_assigned']==2
result=dict(base=BASE,sqlite=sqlite3.sqlite_version,scope='synthetic in-memory SQLite tables, original core SQL, not an Android run',cases=cases)
Path(__file__).with_suffix('.json').write_text(json.dumps(result,ensure_ascii=False,indent=2)+'\n',encoding='utf-8',newline='\n')
print(cases)
