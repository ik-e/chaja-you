-- Run only on an EMPTY disposable PostgreSQL 14 database, after schema.sql.
-- NOT EXECUTED in current environment. Tests DDL only; application transaction tests separate.
\set ON_ERROR_STOP on
BEGIN;
DO $$
DECLARE a bigint; l bigint; s bigint; n int;
BEGIN
 SELECT count(*) INTO n FROM information_schema.columns WHERE table_schema=current_schema() AND table_name IN ('accounts','lessons','platforms','operations');
 IF n<>29 THEN RAISE EXCEPTION 'expected 29 columns, got %',n; END IF;
 INSERT INTO accounts(google_sub) VALUES('synthetic-google-sub') RETURNING id INTO a;
 BEGIN
  INSERT INTO lessons(account_id) VALUES(a);
  RAISE EXCEPTION 'all null unexpectedly accepted';
 EXCEPTION WHEN check_violation THEN NULL; END;
 BEGIN
  INSERT INTO lessons(account_id,draft) VALUES(a,'null'::jsonb);
  RAISE EXCEPTION 'JSON null unexpectedly accepted';
 EXCEPTION WHEN check_violation THEN NULL; END;
 BEGIN
  INSERT INTO lessons(account_id,applied) VALUES(a,'[]'::jsonb);
  RAISE EXCEPTION 'empty applied unexpectedly accepted';
 EXCEPTION WHEN check_violation THEN NULL; END;
 INSERT INTO lessons(account_id,draft) VALUES(a,'{"profile":{},"lesson":{}}') RETURNING id INTO l;
 BEGIN
  UPDATE lessons SET draft=NULL WHERE id=l;
  RAISE EXCEPTION 'all null update accepted';
 EXCEPTION WHEN check_violation THEN NULL; END;
 INSERT INTO operations(account_id,type,operation) VALUES(a,'START','{"definition_id":"SAVE_LESSON","input":{}}') RETURNING id INTO s;
 INSERT INTO operations(account_id,type,record_refs,result) VALUES(a,'END',ARRAY[s],'{}');
 BEGIN
  INSERT INTO operations(account_id,type,record_refs,result) VALUES(a,'END',ARRAY[s],'{}');
  RAISE EXCEPTION 'duplicate end accepted';
 EXCEPTION WHEN unique_violation THEN NULL; END;
 BEGIN
  INSERT INTO operations(account_id,type,record_refs,result) VALUES(a,'END',ARRAY[s,s],'{}');
  RAISE EXCEPTION 'multiple END refs accepted';
 EXCEPTION WHEN check_violation THEN NULL; END;
END $$;
ROLLBACK;
-- Raw START/END payloads intentionally bypass app rules here. This test cannot establish semantic integrity.
