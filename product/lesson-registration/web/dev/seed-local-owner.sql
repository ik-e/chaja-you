-- 로컬 모의 DB 전용: 화면의 기본 사용자(X-Mock-Owner)가 서버에서 활성 계정으로 인정되도록 한 번 넣는다.
-- 운영·공용 DB에는 사용하지 않는다. 같은 값이 이미 있으면 아무것도 바꾸지 않는다.
INSERT INTO accounts (account_id, issuer, subject, lifecycle)
VALUES ('a4a4a4a4-0000-4000-8000-000000000004', 'mock', 'r04-web-local', 'ACTIVE')
ON CONFLICT DO NOTHING;
