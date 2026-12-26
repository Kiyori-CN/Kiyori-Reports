"""Synthetic in-memory SQLite demonstrations. No Android code, app data or catalog files are used."""
import json
from pathlib import Path
import sqlite3
from source import BASE, Tree, read_many
path=Tree().find('QuestionBankDatabase')
_,src,_=next(iter(read_many([path])))
def section(a,b):
    return '\n'.join(src.splitlines()[a-1:b])
def sql_literal(a,b):
    return section(a,b).split('"""')[1]
def mem():return sqlite3.connect(':memory:')
def one(db,q,*args):return db.execute(q,args).fetchone()[0]

state=mem()
state.execute(sql_literal(356,364))
def write_note(q,body,when):
    state.execute(sql_literal(2193,2195),('local',1,q,body,when,when))
def bank(q,answer):
    db=mem()
    db.execute('CREATE TABLE demo(occurrence_id INTEGER PRIMARY KEY AUTOINCREMENT,question_id TEXT,answer TEXT)')
    db.execute("INSERT INTO demo(question_id,answer) VALUES (?,?)",(q,answer))
    return db
old=bank('old-A','A')
new=bank('new-B','B')
slot=old.execute('SELECT * FROM demo').fetchone()
write_note(slot[1],'remember A','2026-01-01')
actual=new.execute('SELECT * FROM demo WHERE occurrence_id=?',(slot[0],)).fetchone()
visible=one(state,section(1996,1996).split('"')[1],'local',actual[0])
assert slot[0]==actual[0] and slot[1]!=actual[1] and visible=='remember A'
write_note(actual[1],'remember B','2026-01-02')
stored=state.execute('SELECT question_id,body FROM question_notes').fetchall()
assert stored==[('old-A','remember B')]
fresh=mem()
for table in ('questions','collections','question_occurrences','source_files','question_versions'):
    fresh.execute('CREATE TABLE '+table+'(id INTEGER PRIMARY KEY)')
    fresh.execute('INSERT INTO '+table+' VALUES (1)')
assert [one(fresh,q.split('"')[1]) for q in section(4433,4435).splitlines()]==[1,1,1]
try:
    fresh.execute(section(249,249).split('"')[1])
    raise AssertionError("expected missing column")
except sqlite3.OperationalError as ex:
    fail=str(ex)
    assert 'relative_path' in fail
rows=[{'occ':1,'answer':'A'},{'occ':2,'answer':'B'}]
shown=[row for row in rows if row['occ'] in (1,)]
answered=sum(bool(row['answer']) for row in rows)
assert answered>len(shown)
result=dict(base=BASE,sqlite=sqlite3.sqlite_version,scope='Synthetic rows and SQLite SQL fragments only. Not Android execution.',
            same_number=dict(old=slot,new=actual,note_visible_when_looking_up_new_number=visible,after_note_edit=stored,
            same_submitted_letter='A',grade_expected='A'==slot[2],grade_against_new='A'==actual[2]),
            metadata_only=dict(five_table_names=True,three_counts=[1,1,1],first_index_error=fail),
            removed_question=dict(original_count=len(rows),remaining=len(shown),answered=answered))
Path(__file__).with_suffix('.json').write_text(json.dumps(result,ensure_ascii=False,indent=2)+'\n',encoding='utf-8',newline='\n')
print(result)
