# DB JSONB 구조 인덱스 — RB-03

[물리 DB 설계서](DB-DESIGN-MENTOR-RB03.md) · [레슨/외부 관측 필드 카탈로그](DB-FIELD-CATALOG-RB03.md). 17개 JSONB 컬럼의 활성 root 및 참조 폐쇄 127개를 전개. 전체 스키마 314개를 모두 DB 필드로 간주하지 않음. 값은 synthetic sample; 공식 validator 및 PostgreSQL 실행은 미실행.

| 테이블 | JSONB 컬럼 | 필수 여부 / 조건 | Root key/value 구조 | 샘플 검증 |
|---|---|---|---|---|
| accounts | `settings` | NOT NULL; empty object => effective preview_enabled=true, local_restore_enabled=false; no explicitly stored preferences | [Store_settings](DB-JSON-01-RB03.md#schema-store_settings) | PASS_SUBSET |
| lessons | `copies` | NOT NULL; DRAFT/LATEST v2 typed content, APPLIED qualified current observations only; absent copy distinct from present | [Store_lesson_copies](DB-JSON-01-RB03.md#schema-store_lesson_copies) | PASS_SUBSET |
| lessons | `shared_target_links` | NOT NULL | [Store_shared_links](DB-JSON-04-RB03.md#schema-store_shared_links) | PASS_SUBSET |
| materials | `media_meta` | NOT NULL | [Store_media_meta](DB-JSON-04-RB03.md#schema-store_media_meta) | PASS_SUBSET |
| materials | `cleanup` | SQL NULL/조건부; required RETIRING/DISPOSED; absent AVAILABLE; actual disposal evidence required DISPOSED | [Store_cleanup](DB-JSON-04-RB03.md#schema-store_cleanup) | SQL_NULL |
| external_accounts | `access_restriction` | SQL NULL/조건부; only actual verified account-wide restriction; per-generation restriction in access_contexts | [Store_access_restriction](DB-JSON-04-RB03.md#schema-store_access_restriction) | SQL_NULL |
| works | `selection` | NOT NULL | [Store_selection](DB-JSON-04-RB03.md#schema-store_selection) | PASS_SUBSET |
| works | `preparation` | NOT NULL | [Store_preparations](DB-JSON-04-RB03.md#schema-store_preparations) | PASS_SUBSET |
| works | `accepted_inputs` | SQL NULL/조건부; null before acceptance; nonempty map after acceptance | [Store_accepted_inputs](DB-JSON-07-RB03.md#schema-store_accepted_inputs) | PASS_SUBSET |
| works | `current_state` | NOT NULL | [Store_current_state](DB-JSON-07-RB03.md#schema-store_current_state) | PASS_SUBSET |
| access_contexts | `scope` | NOT NULL | [Store_access_scope](DB-JSON-08-RB03.md#schema-store_access_scope) | PASS_SUBSET |
| command_records | `target_scope` | SQL NULL/조건부; expired minimized record has no active scope | [Store_command_scope](DB-JSON-09-RB03.md#schema-store_command_scope) | PASS_SUBSET |
| command_records | `receipt` | SQL NULL/조건부; required committed/rejected; absent reserved/expired; selection_change_no if present is nonnegative safe integer; rejected receipt requires reason_code, exact kind/row and conditional projection rules still enforced by gateway. | [Store_receipt](DB-JSON-09-RB03.md#schema-store_receipt) | PASS_SUBSET |
| history | `source` | NOT NULL | [Store_record_source](DB-JSON-09-RB03.md#schema-store_record_source) | PASS_SUBSET |
| history | `scope` | NOT NULL | [Store_record_scope](DB-JSON-04-RB03.md#schema-store_record_scope) | PASS_SUBSET |
| history | `correlation` | NOT NULL | [Store_correlation](DB-JSON-09-RB03.md#schema-store_correlation) | PASS_SUBSET |
| history | `facts` | NOT NULL | [Store_record_facts](DB-JSON-09-RB03.md#schema-store_record_facts) | PASS_SUBSET |

## 상세 문서별 구조

### [상세 사전 01](DB-JSON-01-RB03.md) · 16개 정의

[Store_settings](DB-JSON-01-RB03.md#schema-store_settings) · [Store_lesson_copies](DB-JSON-01-RB03.md#schema-store_lesson_copies) · [Store_draft_copy](DB-JSON-01-RB03.md#schema-store_draft_copy) · [Store_lesson_content](DB-JSON-01-RB03.md#schema-store_lesson_content) · [LessonContent](DB-JSON-01-RB03.md#schema-lessoncontent) · [CommonFields](DB-JSON-01-RB03.md#schema-commonfields) · [Catalog_credential](DB-JSON-01-RB03.md#schema-catalog_credential) · [Catalog_material_ref](DB-JSON-01-RB03.md#schema-catalog_material_ref) · [UUID](DB-JSON-01-RB03.md#schema-uuid) · [PublicLocator](DB-JSON-01-RB03.md#schema-publiclocator) · [Catalog_location](DB-JSON-01-RB03.md#schema-catalog_location) · [Catalog_contact](DB-JSON-01-RB03.md#schema-catalog_contact) · [Catalog_curriculum_item](DB-JSON-01-RB03.md#schema-catalog_curriculum_item) · [Catalog_price](DB-JSON-01-RB03.md#schema-catalog_price) · [Catalog_delivery](DB-JSON-01-RB03.md#schema-catalog_delivery) · [Platform](DB-JSON-01-RB03.md#schema-platform)

### [상세 사전 02](DB-JSON-02-RB03.md) · 4개 정의

[OverrideFields](DB-JSON-02-RB03.md#schema-overridefields) · [PriceOverride](DB-JSON-02-RB03.md#schema-priceoverride) · [PriceEdit](DB-JSON-02-RB03.md#schema-priceedit) · [PricePatch](DB-JSON-02-RB03.md#schema-pricepatch)

### [상세 사전 03](DB-JSON-03-RB03.md) · 16개 정의

[PriceSubfieldPatch](DB-JSON-03-RB03.md#schema-pricesubfieldpatch) · [Catalog_package](DB-JSON-03-RB03.md#schema-catalog_package) · [Catalog_add_option](DB-JSON-03-RB03.md#schema-catalog_add_option) · [Catalog_qa](DB-JSON-03-RB03.md#schema-catalog_qa) · [Catalog_time_range](DB-JSON-03-RB03.md#schema-catalog_time_range) · [Catalog_tutor_channel](DB-JSON-03-RB03.md#schema-catalog_tutor_channel) · [Catalog_curriculum_package](DB-JSON-03-RB03.md#schema-catalog_curriculum_package) · [Catalog_portfolio_item](DB-JSON-03-RB03.md#schema-catalog_portfolio_item) · [Timestamp](DB-JSON-03-RB03.md#schema-timestamp) · [Store_latest_copy](DB-JSON-03-RB03.md#schema-store_latest_copy) · [Store_applied_copy](DB-JSON-03-RB03.md#schema-store_applied_copy) · [Store_applied_target](DB-JSON-03-RB03.md#schema-store_applied_target) · [Pointer](DB-JSON-03-RB03.md#schema-pointer) · [Store_applied_fact](DB-JSON-03-RB03.md#schema-store_applied_fact) · [Catalog_observed_price](DB-JSON-03-RB03.md#schema-catalog_observed_price) · [Catalog_observed_media](DB-JSON-03-RB03.md#schema-catalog_observed_media)

### [상세 사전 04](DB-JSON-04-RB03.md) · 18개 정의

[Catalog_observed_credential](DB-JSON-04-RB03.md#schema-catalog_observed_credential) · [Catalog_prerequisite](DB-JSON-04-RB03.md#schema-catalog_prerequisite) · [Store_shared_links](DB-JSON-04-RB03.md#schema-store_shared_links) · [Store_shared_link](DB-JSON-04-RB03.md#schema-store_shared_link) · [Store_media_meta](DB-JSON-04-RB03.md#schema-store_media_meta) · [Store_cleanup](DB-JSON-04-RB03.md#schema-store_cleanup) · [Store_access_restriction](DB-JSON-04-RB03.md#schema-store_access_restriction) · [Store_record_scope](DB-JSON-04-RB03.md#schema-store_record_scope) · [Store_selection](DB-JSON-04-RB03.md#schema-store_selection) · [Store_goal_selection](DB-JSON-04-RB03.md#schema-store_goal_selection) · [Store_target_spec](DB-JSON-04-RB03.md#schema-store_target_spec) · [Store_query_spec](DB-JSON-04-RB03.md#schema-store_query_spec) · [QuerySpec](DB-JSON-04-RB03.md#schema-queryspec) · [QueryPurpose](DB-JSON-04-RB03.md#schema-querypurpose) · [QueryRoute](DB-JSON-04-RB03.md#schema-queryroute) · [PriorEffect](DB-JSON-04-RB03.md#schema-prioreffect) · [Store_route_basis](DB-JSON-04-RB03.md#schema-store_route_basis) · [Store_preparations](DB-JSON-04-RB03.md#schema-store_preparations)

### [상세 사전 05](DB-JSON-05-RB03.md) · 1개 정의

[Store_preparation](DB-JSON-05-RB03.md#schema-store_preparation)

### [상세 사전 06](DB-JSON-06-RB03.md) · 2개 정의

[InputFields](DB-JSON-06-RB03.md#schema-inputfields) · [Store_issue](DB-JSON-06-RB03.md#schema-store_issue)

### [상세 사전 07](DB-JSON-07-RB03.md) · 20개 정의

[PreparationIssue](DB-JSON-07-RB03.md#schema-preparationissue) · [IssueAlternative](DB-JSON-07-RB03.md#schema-issuealternative) · [Store_impact_locator](DB-JSON-07-RB03.md#schema-store_impact_locator) · [ImpactLocator](DB-JSON-07-RB03.md#schema-impactlocator) · [Store_effect_plan](DB-JSON-07-RB03.md#schema-store_effect_plan) · [Store_claim](DB-JSON-07-RB03.md#schema-store_claim) · [Store_canonical_account](DB-JSON-07-RB03.md#schema-store_canonical_account) · [Store_consent](DB-JSON-07-RB03.md#schema-store_consent) · [Digest](DB-JSON-07-RB03.md#schema-digest) · [Store_i2_basis](DB-JSON-07-RB03.md#schema-store_i2_basis) · [LatestBasis](DB-JSON-07-RB03.md#schema-latestbasis) · [ProfileIdentity](DB-JSON-07-RB03.md#schema-profileidentity) · [Environment](DB-JSON-07-RB03.md#schema-environment) · [PreparationOrigins](DB-JSON-07-RB03.md#schema-preparationorigins) · [PreparationOrigin](DB-JSON-07-RB03.md#schema-preparationorigin) · [Store_accepted_inputs](DB-JSON-07-RB03.md#schema-store_accepted_inputs) · [Store_accepted_input](DB-JSON-07-RB03.md#schema-store_accepted_input) · [Store_admission](DB-JSON-07-RB03.md#schema-store_admission) · [AdmissionV09](DB-JSON-07-RB03.md#schema-admissionv09) · [Store_current_state](DB-JSON-07-RB03.md#schema-store_current_state)

### [상세 사전 08](DB-JSON-08-RB03.md) · 10개 정의

[Store_goal_state](DB-JSON-08-RB03.md#schema-store_goal_state) · [Store_effect_state](DB-JSON-08-RB03.md#schema-store_effect_state) · [Store_claim_resolution](DB-JSON-08-RB03.md#schema-store_claim_resolution) · [Store_effect_assessment](DB-JSON-08-RB03.md#schema-store_effect_assessment) · [Store_dispatch](DB-JSON-08-RB03.md#schema-store_dispatch) · [Store_execution_guard](DB-JSON-08-RB03.md#schema-store_execution_guard) · [Store_access_scope](DB-JSON-08-RB03.md#schema-store_access_scope) · [Store_access_goal](DB-JSON-08-RB03.md#schema-store_access_goal) · [Store_goal_permission](DB-JSON-08-RB03.md#schema-store_goal_permission) · [Store_account_check](DB-JSON-08-RB03.md#schema-store_account_check)

### [상세 사전 09](DB-JSON-09-RB03.md) · 17개 정의

[Store_command_scope](DB-JSON-09-RB03.md#schema-store_command_scope) · [CommandKind](DB-JSON-09-RB03.md#schema-commandkind) · [Store_receipt](DB-JSON-09-RB03.md#schema-store_receipt) · [Store_receipt_resolution](DB-JSON-09-RB03.md#schema-store_receipt_resolution) · [NotAcceptedGoal](DB-JSON-09-RB03.md#schema-notacceptedgoal) · [Store_record_source](DB-JSON-09-RB03.md#schema-store_record_source) · [Store_correlation](DB-JSON-09-RB03.md#schema-store_correlation) · [Store_evaluation_basis](DB-JSON-09-RB03.md#schema-store_evaluation_basis) · [Store_record_facts](DB-JSON-09-RB03.md#schema-store_record_facts) · [Store_facts_INTAKE](DB-JSON-09-RB03.md#schema-store_facts_intake) · [Store_facts_COMMAND](DB-JSON-09-RB03.md#schema-store_facts_command) · [Store_facts_PREPARATION](DB-JSON-09-RB03.md#schema-store_facts_preparation) · [Store_facts_APPROVAL](DB-JSON-09-RB03.md#schema-store_facts_approval) · [ApprovalRecord](DB-JSON-09-RB03.md#schema-approvalrecord) · [ApprovalEvidence](DB-JSON-09-RB03.md#schema-approvalevidence) · [ApprovalGoalBasis](DB-JSON-09-RB03.md#schema-approvalgoalbasis) · [Store_facts_ACCEPTANCE](DB-JSON-09-RB03.md#schema-store_facts_acceptance)

### [상세 사전 10](DB-JSON-10-RB03.md) · 10개 정의

[Store_facts_ATTEMPT](DB-JSON-10-RB03.md#schema-store_facts_attempt) · [Store_facts_QUERY](DB-JSON-10-RB03.md#schema-store_facts_query) · [Store_facts_OBSERVATION](DB-JSON-10-RB03.md#schema-store_facts_observation) · [Store_facts_JUDGMENT](DB-JSON-10-RB03.md#schema-store_facts_judgment) · [Store_facts_ERROR](DB-JSON-10-RB03.md#schema-store_facts_error) · [Store_facts_INCIDENT](DB-JSON-10-RB03.md#schema-store_facts_incident) · [Store_facts_ACTION](DB-JSON-10-RB03.md#schema-store_facts_action) · [Store_facts_MEASUREMENT](DB-JSON-10-RB03.md#schema-store_facts_measurement) · [Store_facts_CLEANUP](DB-JSON-10-RB03.md#schema-store_facts_cleanup) · [Store_facts_RETENTION](DB-JSON-10-RB03.md#schema-store_facts_retention)

### [상세 사전 11](DB-JSON-11-RB03.md) · 13개 정의

[Store_facts_BINDING](DB-JSON-11-RB03.md#schema-store_facts_binding) · [Store_facts_ACCESS](DB-JSON-11-RB03.md#schema-store_facts_access) · [Store_facts_IDENTITY](DB-JSON-11-RB03.md#schema-store_facts_identity) · [Store_facts_MUTATION](DB-JSON-11-RB03.md#schema-store_facts_mutation) · [Store_impact_basis](DB-JSON-11-RB03.md#schema-store_impact_basis) · [ImpactBlocker](DB-JSON-11-RB03.md#schema-impactblocker) · [ImpactOperation](DB-JSON-11-RB03.md#schema-impactoperation) · [Store_facts_RESPONSE](DB-JSON-11-RB03.md#schema-store_facts_response) · [Store_facts_EFFECT](DB-JSON-11-RB03.md#schema-store_facts_effect) · [Store_facts_OPPORTUNITY](DB-JSON-11-RB03.md#schema-store_facts_opportunity) · [Store_facts_CONSENT](DB-JSON-11-RB03.md#schema-store_facts_consent) · [Store_facts_QUALIFICATION](DB-JSON-11-RB03.md#schema-store_facts_qualification) · [Store_verified_order_basis](DB-JSON-11-RB03.md#schema-store_verified_order_basis)

## 검증과 해석

- 활성 정의에서 재귀 참조 누락 0, 17 root 모두 연결, 전개 정의 127개. SQL NULL 제외 15개 root 샘플은 사용된 키워드의 자체 subset 검사 통과. 2개 SQL NULL은 JSON Schema에 null로 넣어 검증하지 않음.
- 정의 단위 합성 전체 sample 127개, 미확보 0개; 키/동적값/분기 예시 660/660개. IssueAlternative.answer_patch는 활성 InputFields의 VALUE 분기와 최소 키 조건에 직접 대조하여 예시를 보완. 활성 원문/기존 fixture가 우선. 이는 공식 Draft 2020-12 결과나 제품 수용 판정이 아니다.
- 예시의 의미상 실제 권리·외부 효과·실제 FK 정합성은 증명하지 않는다. JSON 내부 참조·owner·상태 전이·정확 명령/근거 및 lifecycle은 제한된 트랜잭션 gateway에서 추가 검증. DDL의 JSON object CHECK만으로 충분하다고 주장하지 않는다.
