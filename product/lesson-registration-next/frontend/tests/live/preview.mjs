/** Loopback-only, isolated DB and synthetic adapters; never connect a production DSN. */
import { startLive } from './gateway.mjs';
const dsn = 'host=127.0.0.1 port=15439 user=integration password=integration-test-only dbname=integration';
const python = process.env.LIVE_PYTHON;
if (!python) throw new Error('Use the local backend test venv');
const live = await startLive({ python, dsn, listenPort: 15175 });
await live.set({ sub: 'isolated-frontend-preview-20261227', supported: true });
console.log('ISOLATED MOCK PLATFORM PREVIEW', live.origin);
let closing = false;
const close = async () => { if (closing) return; closing = true; await live.close(); process.exit(0); };
process.on('SIGINT', close);
process.on('SIGTERM', close);
