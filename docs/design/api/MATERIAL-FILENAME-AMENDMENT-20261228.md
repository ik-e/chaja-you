# Material original filename amendment (2026-12-28 QA)

Scope: L01/L04/L05 material request and L03 material response; FILE-01 upload and authorized download are unchanged. The optional `original_filename` JSON property is user-selected upload basename metadata, not a storage path, URL, identifier, MIME claim or authorization. It is limited to 1–255 characters, forbids separators, control characters, "." and "..", and is recorded only for internal owner-scoped uploads. Its absence means unknown. Imported media and legacy records must not be assigned guessed filenames.

Snapshot saves preserve the name for an existing URL when older clients omit it; changing a previously stored name is rejected. Existing URL ownership, material purpose, target resolution, scope, and cleanup constraints continue to apply. Each attachment is still located by its original purpose and exact pointer. The UI uses the original name if present; URLs and legacy material placeholders remain display-only. F01 identity/size/hash/MIME checks and F02 authorization are unchanged.

The OpenAPI 17.5 public wire schema is extended in both canonical and runtime copies. PostgreSQL migration V14 replaces the material-check function under the deployment migration fence; V12 and V13 remain immutable. Deploy the migration before the new backend/frontend, including existing V13 databases. Existing rows are not rewritten. Runtime rollback must retain compatibility with V14 migration history.

Validation: API route tests exercise upload, save, read, subsequent save, legacy omission, invalid names, and other-account access. Frontend codecs exercise snapshot rehydration, serialization, and equality. Actual PostgreSQL execution is still a release gate; pinned-migration and V13 upgrade-runner tests do not replace it.
