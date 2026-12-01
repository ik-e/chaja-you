"""SQLite synthetic compatibility experiment only; NOT PostgreSQL DDL/load/production."""
import sqlite3, json
c=sqlite3.connect(':memory:'); c.execute('PRAGMA foreign_keys=ON')
c.executescript('''
CREATE TABLE old_source(id TEXT PRIMARY KEY, owner TEXT NOT NULL, prev TEXT, raw TEXT NOT NULL, at TEXT NOT NULL);
CREATE TABLE old_asset(id TEXT PRIMARY KEY, owner TEXT NOT NULL, rights INTEGER NOT NULL);
CREATE TABLE old_source_asset(source TEXT REFERENCES old_source(id), asset TEXT REFERENCES old_asset(id), ord INTEGER, PRIMARY KEY(source,asset));
CREATE TABLE material(id TEXT PRIMARY KEY, owner TEXT NOT NULL, legacy_id TEXT UNIQUE NOT NULL, legacy_rights INTEGER NOT NULL, current_rights INTEGER NOT NULL);
CREATE TABLE compact_source(id TEXT PRIMARY KEY, owner TEXT NOT NULL, prev TEXT, raw TEXT NOT NULL, at TEXT NOT NULL, refs TEXT NOT NULL CHECK(json_valid(refs) AND json_type(refs)='array'), UNIQUE(owner,id), FOREIGN KEY(owner,prev) REFERENCES compact_source(owner,id));
CREATE INDEX compact_source_owner_order ON compact_source(owner,at DESC,id DESC);
''')
results=[]
def check(name,actual,expected):
    results.append({'id':name,'actual':actual,'expected':expected,'pass':actual==expected})
def insert(owner,sid,prev,raw,at,refs):
    with c:
        if len(set(refs))!=len(refs): raise ValueError('duplicate ref')
        if not raw.strip() and not refs: raise ValueError('empty source')
        for r in refs:
            if c.execute('SELECT 1 FROM material WHERE id=? AND owner=? AND current_rights=1',(r,owner)).fetchone() is None: raise ValueError('invalid or unpermitted ref')
        c.execute('INSERT INTO compact_source VALUES(?,?,?,?,?,?)',(sid,owner,prev,raw,at,json.dumps(refs)))
def view(table,owner,sid):
    row=c.execute(f'SELECT id,prev,raw,at FROM {table} WHERE owner=? AND id=?',(owner,sid)).fetchone()
    if row is None:return None
    if table=='old_source': refs=c.execute('SELECT a.id,a.rights FROM old_source_asset sa JOIN old_asset a ON a.id=sa.asset WHERE sa.source=? AND a.owner=? ORDER BY sa.ord',(sid,owner)).fetchall()
    else:refs=c.execute('SELECT m.legacy_id,m.legacy_rights FROM compact_source s,json_each(s.refs) j JOIN material m ON m.id=j.value AND m.owner=s.owner WHERE s.id=? AND s.owner=? ORDER BY CAST(j.key AS INTEGER)',(sid,owner)).fetchall()
    return [*row,refs]
def listing(table,owner,after=None):
    q=f'SELECT id,at FROM {table} WHERE owner=?'; args=[owner]
    if after:q+=' AND (at<? OR (at=? AND id<?))';args.extend([after[1],after[1],after[0]])
    return c.execute(q+' ORDER BY at DESC,id DESC LIMIT 1',args).fetchall()
def rejected(fn):
    try:fn();return False
    except (ValueError,sqlite3.IntegrityError):return True
with c:
    c.executemany('INSERT INTO old_asset VALUES(?,?,?)',[('asset-a','a',1),('asset-b','a',1),('asset-c','b',1)])
    c.executemany('INSERT INTO material VALUES(?,?,?,?,?)',[('m-a','a','asset-a',1,1),('m-b','a','asset-b',1,1),('m-c','b','asset-c',1,1)])
at='2026-12-01T09:00:00Z'
for sid,prev,raw,refs in [('src-a',None,'First',['m-b','m-a']),('src-b','src-a','Second',['m-a'])]:
    insert('a',sid,prev,raw,at,refs)
    with c:
        c.execute('INSERT INTO old_source VALUES(?,?,?,?,?)',(sid,'a',prev,raw,at))
        c.executemany('INSERT INTO old_source_asset VALUES(?,?,?)',[(sid,r.replace('m-','asset-'),i) for i,r in enumerate(refs)])
check('SQ01',view('compact_source','a','src-a'),view('old_source','a','src-a'))
check('SQ02',view('compact_source','a','src-b'),view('old_source','a','src-b'))
check('SQ03',listing('compact_source','a'),listing('old_source','a'))
check('SQ04',listing('compact_source','a',('src-b',at)),listing('old_source','a',('src-b',at)))
check('SQ05',view('compact_source','b','src-a'),None)
check('SQ06',rejected(lambda:insert('b','src-c','src-a','cross owner',at,['m-c'])),True)
check('SQ07',rejected(lambda:insert('a','src-c',None,'cross asset',at,['m-c'])),True)
check('SQ08',rejected(lambda:insert('a','src-c',None,'duplicate',at,['m-a','m-a'])),True)
check('SQ09',rejected(lambda:insert('a','src-c',None,'',at,[])),True)
with c:c.execute('UPDATE material SET current_rights=0 WHERE id=?',('m-a',))
check('SQ10',view('compact_source','a','src-a'),view('old_source','a','src-a'))
check('SQ11',rejected(lambda:insert('a','src-c',None,'reuse denied',at,['m-a'])),True)
# Restricted writer, not a foreign key on array elements. Deletion checks exact references.
def purge(owner,mid):
    with c:
        if c.execute('SELECT 1 FROM compact_source s,json_each(s.refs) j WHERE s.owner=? AND j.value=?',(owner,mid)).fetchone(): raise ValueError('live source reference')
        c.execute('DELETE FROM material WHERE owner=? AND id=?',(owner,mid))
check('SQ12',rejected(lambda:purge('a','m-a')),True)
check('SQ13',c.execute('SELECT count(*) FROM compact_source').fetchone()[0],2)
# JSON elements have no FK. A direct writer bypass can create dangling material refs.
with c:c.execute('INSERT INTO compact_source VALUES(?,?,?,?,?,?)',('unsafe','a',None,'unsafe',at,'["missing"]'))
check('SQ14',c.execute('SELECT count(*) FROM compact_source s,json_each(s.refs) j LEFT JOIN material m ON m.id=j.value AND m.owner=s.owner WHERE m.id IS NULL').fetchone()[0],1)
print(json.dumps({'status':'sqlite_synthetic_only','total':len(results),'passed':sum(r['pass'] for r in results),'results':results},indent=2))
assert all(r['pass'] for r in results)
