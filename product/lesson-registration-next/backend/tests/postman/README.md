# Isolated Postman/Newman contract regression

These are the local synthetic API fixtures and eight Newman collections developed during the integration. They use the actual FastAPI router with fake accounts, storage and external platform adapters; they are not proof of real platform effects. The environments contain loopback addresses only and empty runtime IDs/tokens.

From backend with its locked development dependencies installed, start one fixture:

- Port 18179: `python tests/postman/runtime_w03_fixture.py` (smoke, branch, W03 ready).
- Port 18178: `python tests/postman/runtime_product_fixture.py` (partial, W01, remaining, final reference, final residual).

With Newman installed, use `newman run tests/postman/runtime-smoke-collection.json -e tests/postman/runtime-smoke-environment.json` and corresponding collection/environment pairs. Restart the fixture between independent suites. Never point these fixture-only requests at development user data or production. Keep raw Newman reports local because they can include synthetic cookie/CSRF values.

Historical local run: 181 requests, 186 assertions, zero failures against the previous integration candidate. These eight collections have been transferred and paths made portable. The final upload candidate requires a fresh Newman run, including the newer W02 login-cancel route.
