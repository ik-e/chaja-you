-- 로컬 모의 DB 전용: 화면의 기본 사용자(X-Mock-Owner)가 서버에서 활성 계정으로 인정되도록 한 번 넣는다.
-- 운영·공용 DB에는 사용하지 않는다. 같은 값이 이미 있으면 아무것도 바꾸지 않는다.
INSERT INTO accounts (account_id, issuer, subject, lifecycle)
VALUES ('a4a4a4a4-0000-4000-8000-000000000004', 'mock', 'r04-web-local', 'ACTIVE')
ON CONFLICT DO NOTHING;

-- 연결된 크몽 계정(모의). 계정 연결 API가 생기기 전까지 화면이 이 값을 쓴다.
INSERT INTO external_accounts (external_account_id, owner_id, platform_id, environment, identity_namespace, native_account_key, link_state, identity_evidence_id)
VALUES ('a4a4a4a4-0000-4000-8000-0000000000e1', 'a4a4a4a4-0000-4000-8000-000000000004', 'PL01', 'MOCK', 'ns', 'r04-native-1', 'LINKED', 'a4a4a4a4-0000-4000-8000-0000000000e2')
ON CONFLICT DO NOTHING;
