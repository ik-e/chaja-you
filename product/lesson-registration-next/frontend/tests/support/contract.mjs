import { readFileSync } from 'node:fs';
import { createValidator } from './schema.mjs';

// 제품 폴더 안의 계약 사본을 읽는다(docs/design/api/openapi-v17.5.json과 같은 파일, R03 소유).
export const openapi = JSON.parse(readFileSync(new URL('../../../backend/app/schemas/openapi-v17.5.json', import.meta.url), 'utf8'));
export const validate = createValidator(openapi);
export const operations = Object.entries(openapi.paths).flatMap(([path, methods]) =>
  Object.entries(methods).filter(([, op]) => op.operationId).map(([method, op]) => ({ id: op.operationId, method: method.toUpperCase(), path, op })));
