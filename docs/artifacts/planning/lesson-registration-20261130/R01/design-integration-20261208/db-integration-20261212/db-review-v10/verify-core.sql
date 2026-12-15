\set ON_ERROR_STOP on
SET search_path=chaja_db_review,pg_catalog;
BEGIN;
CREATE TEMP TABLE core_results(name text,result text);
CREATE FUNCTION pg_temp.verify(label text, stmt text, expected text DEFAULT NULL) RETURNS void LANGUAGE plpgsql AS $$
DECLARE state text;
BEGIN
 BEGIN
  EXECUTE stmt;
 EXCEPTION WHEN OTHERS THEN
  GET STACKED DIAGNOSTICS state=RETURNED_SQLSTATE;
 END;
 IF state IS DISTINCT FROM expected THEN RAISE EXCEPTION '%: expected %, got %',label,expected,state; END IF;
 INSERT INTO core_results VALUES(label,'PASS');
END $$;
CREATE FUNCTION pg_temp.truth(label text, value boolean) RETURNS void LANGUAGE plpgsql AS $$
BEGIN
 IF value IS DISTINCT FROM true THEN RAISE EXCEPTION 'assertion failed: %',label; END IF;
 INSERT INTO core_results VALUES(label,'PASS');
END $$;
SELECT pg_temp.truth('4 tables 32 columns',(SELECT count(*)=32 AND count(DISTINCT table_name)=4 FROM information_schema.columns WHERE table_schema='chaja_db_review'));
SELECT pg_temp.truth('core 6/10/8 columns',(SELECT count(*) FILTER(WHERE table_name='accounts')=6 AND count(*) FILTER(WHERE table_name='lessons')=10 AND count(*) FILTER(WHERE table_name='platforms')=8 FROM information_schema.columns WHERE table_schema='chaja_db_review'));
SELECT pg_temp.truth('settings absent',NOT EXISTS(SELECT 1 FROM information_schema.columns WHERE table_schema='chaja_db_review' AND column_name='settings'));
SELECT pg_temp.verify('account insert',$q$INSERT INTO accounts(id,version,google_sub) OVERRIDING SYSTEM VALUE VALUES(1,1,'synthetic-sub-1')$q$,NULL);
SELECT pg_temp.verify('duplicate subject',$q$INSERT INTO accounts(id,version,google_sub) OVERRIDING SYSTEM VALUE VALUES(2,1,'synthetic-sub-1')$q$,'23505');
SELECT pg_temp.verify('blank subject',$q$INSERT INTO accounts(id,version,google_sub) OVERRIDING SYSTEM VALUE VALUES(2,1,' ')$q$,'23514');
SELECT pg_temp.verify('positive version',$q$INSERT INTO accounts(id,version,google_sub) OVERRIDING SYSTEM VALUE VALUES(2,0,'synthetic-sub-2')$q$,'23514');
SELECT pg_temp.verify('immutable subject',$q$UPDATE accounts SET google_sub='changed' WHERE id=1$q$,'P0001');
SELECT pg_temp.verify('second owner',$q$INSERT INTO accounts(id,version,google_sub) OVERRIDING SYSTEM VALUE VALUES(2,1,'synthetic-sub-2')$q$,NULL);
SELECT pg_temp.verify('logical retire',$q$UPDATE accounts SET retired_at=clock_timestamp(),updated_at=clock_timestamp() WHERE id=2$q$,NULL);
SELECT pg_temp.verify('restore same identity',$q$UPDATE accounts SET retired_at=NULL,updated_at=clock_timestamp() WHERE id=2$q$,NULL);
SELECT pg_temp.verify('draft only',$q$INSERT INTO lessons(id,version,account_id,draft) VALUES('00000000-0000-4000-8000-000000000001',1,1,'{"lesson":{"title":"test"}}')$q$,NULL);
SELECT pg_temp.verify('active requires snapshot',$q$INSERT INTO lessons(id,version,account_id) VALUES('00000000-0000-4000-8000-000000000002',1,1)$q$,'23514');
SELECT pg_temp.verify('owner FK',$q$INSERT INTO lessons(id,version,account_id,draft) VALUES('00000000-0000-4000-8000-000000000002',1,999,'{}')$q$,'23503');
SELECT pg_temp.verify('JSON null not SQL null',$q$UPDATE lessons SET latest='null' WHERE id='00000000-0000-4000-8000-000000000001'$q$,'23514');
SELECT pg_temp.verify('draft array invalid',$q$UPDATE lessons SET draft='[]' WHERE id='00000000-0000-4000-8000-000000000001'$q$,'23514');
SELECT pg_temp.verify('owner immutable',$q$UPDATE lessons SET account_id=2 WHERE id='00000000-0000-4000-8000-000000000001'$q$,'P0001');
SELECT pg_temp.verify('referenced owner delete denied',$q$DELETE FROM accounts WHERE id=1$q$,'23503');
SELECT pg_temp.verify('confirm latest',$q$UPDATE lessons SET latest=draft WHERE id='00000000-0000-4000-8000-000000000001'$q$,NULL);
SELECT pg_temp.verify('exact material targets',$q$UPDATE lessons SET materials='[{"url":"https://storage.example.invalid/a.png","targets":["/draft/lesson","/latest/lesson"]}]' WHERE id='00000000-0000-4000-8000-000000000001'$q$,NULL);
SELECT pg_temp.verify('duplicate URL different targets',$q$UPDATE lessons SET materials='[{"url":"https://storage.example.invalid/a.png","targets":["/draft/lesson"]},{"url":"https://storage.example.invalid/a.png","targets":["/latest/lesson"]}]' WHERE id='00000000-0000-4000-8000-000000000001'$q$,'23514');
SELECT pg_temp.verify('duplicate pointer',$q$UPDATE lessons SET materials='[{"url":"https://storage.example.invalid/a.png","targets":["/draft/lesson","/draft/lesson"]}]' WHERE id='00000000-0000-4000-8000-000000000001'$q$,'23514');
SELECT pg_temp.verify('scalar target rejected',$q$UPDATE lessons SET materials='[{"url":"https://storage.example.invalid/a.png","targets":["/draft/lesson/title"]}]' WHERE id='00000000-0000-4000-8000-000000000001'$q$,'23514');
SELECT pg_temp.verify('missing target rejected',$q$UPDATE lessons SET materials='[{"url":"https://storage.example.invalid/a.png","targets":["/draft/lesson/packages/0"]}]' WHERE id='00000000-0000-4000-8000-000000000001'$q$,'23514');
SELECT pg_temp.verify('clear referenced draft rejected',$q$UPDATE lessons SET draft=NULL WHERE id='00000000-0000-4000-8000-000000000001'$q$,'23514');
SELECT pg_temp.verify('atomic detach clear draft',$q$UPDATE lessons SET materials='[{"url":"https://storage.example.invalid/a.png","targets":["/latest/lesson"]}]',draft=NULL WHERE id='00000000-0000-4000-8000-000000000001'$q$,NULL);
SELECT pg_temp.verify('non HTTPS material',$q$UPDATE lessons SET materials='[{"url":"http://example.invalid/a","targets":[]}]' WHERE id='00000000-0000-4000-8000-000000000001'$q$,'23514');
SELECT pg_temp.verify('applied basic shape not nested FK proof',$q$UPDATE lessons SET applied='{"content":{},"applied_refs":[{"platform_id":1,"url":"https://example.invalid/post/1","record_id":7}]}' WHERE id='00000000-0000-4000-8000-000000000001'$q$,NULL);
SELECT pg_temp.verify('empty applied refs',$q$UPDATE lessons SET applied='{"content":{},"applied_refs":[]}' WHERE id='00000000-0000-4000-8000-000000000001'$q$,'23514');
SELECT pg_temp.verify('duplicate applied object',$q$UPDATE lessons SET applied='{"content":{},"applied_refs":[{"platform_id":1,"url":"https://example.invalid/post/1","record_id":7},{"platform_id":1,"url":"https://example.invalid/post/1","record_id":7}]}' WHERE id='00000000-0000-4000-8000-000000000001'$q$,'23514');
SELECT pg_temp.verify('fractional platform ID',$q$UPDATE lessons SET applied='{"content":{},"applied_refs":[{"platform_id":1.5,"url":"https://example.invalid/post/1","record_id":7}]}' WHERE id='00000000-0000-4000-8000-000000000001'$q$,'23514');
SELECT pg_temp.verify('applied template URL',$q$UPDATE lessons SET applied='{"content":{},"applied_refs":[{"platform_id":1,"url":"https://example.invalid/post/{id}","record_id":7}]}' WHERE id='00000000-0000-4000-8000-000000000001'$q$,'23514');
SELECT pg_temp.verify('applied missing authority',$q$UPDATE lessons SET applied='{"content":{},"applied_refs":[{"platform_id":1,"url":"https:///post/1","record_id":7}]}' WHERE id='00000000-0000-4000-8000-000000000001'$q$,'23514');
SELECT pg_temp.verify('applied userinfo',$q$UPDATE lessons SET applied='{"content":{},"applied_refs":[{"platform_id":1,"url":"https://user@example.invalid/post/1","record_id":7}]}' WHERE id='00000000-0000-4000-8000-000000000001'$q$,'23514');
SELECT pg_temp.verify('platform initial',$q$INSERT INTO platforms(id,version,name,homepage_url) OVERRIDING SYSTEM VALUE VALUES(1,1,'Synthetic','https://example.invalid/')$q$,NULL);
SELECT pg_temp.verify('platform whitespace',$q$UPDATE platforms SET name=chr(9) WHERE id=1$q$,'23514');
SELECT pg_temp.verify('homepage missing authority',$q$UPDATE platforms SET homepage_url='https:///x' WHERE id=1$q$,'23514');
SELECT pg_temp.verify('homepage template',$q$UPDATE platforms SET homepage_url='https://example.invalid/{id}' WHERE id=1$q$,'23514');
SELECT pg_temp.verify('reference template and fragment valid',$q$UPDATE platforms SET reference='[{"page_url":"https://example.invalid/{id}#create","items":[],"access":["LOGIN"]}]' WHERE id=1$q$,NULL);
SELECT pg_temp.verify('duplicate page URL',$q$UPDATE platforms SET reference='[{"page_url":"https://example.invalid/{id}","items":[]},{"page_url":"https://example.invalid/{id}","items":[]}]' WHERE id=1$q$,'23514');
SELECT pg_temp.verify('empty reference array',$q$UPDATE platforms SET reference='[]' WHERE id=1$q$,'23514');
SELECT pg_temp.verify('items invalid type',$q$UPDATE platforms SET reference='[{"page_url":"https://example.invalid/","items":{}}]' WHERE id=1$q$,'23514');
SELECT pg_temp.verify('platform ID immutable',$q$UPDATE platforms SET id=2 WHERE id=1$q$,'P0001');
SELECT pg_temp.verify('logical lesson retire preserves content',$q$UPDATE lessons SET retired_at=clock_timestamp(),updated_at=clock_timestamp() WHERE id='00000000-0000-4000-8000-000000000001'$q$,NULL);
SELECT pg_temp.truth('support false default',(SELECT NOT is_supported FROM platforms WHERE id=1));
SELECT pg_temp.truth('retired contents retained',(SELECT latest IS NOT NULL AND applied IS NOT NULL FROM lessons WHERE id='00000000-0000-4000-8000-000000000001'));
SELECT name,result FROM core_results ORDER BY name;
SELECT 'CORE_PG_PASS='||count(*) FROM core_results;
ROLLBACK;
