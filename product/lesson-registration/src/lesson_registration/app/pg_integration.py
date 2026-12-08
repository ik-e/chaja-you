"""Real-port composition for the R03 server (``LR_PORTS=integration``). CANDIDATE: R05's facade is not in the tree yet.

The default server runs MOCK ports and counts only as an independent test. This entry connects the real modules:

  preparer   R02's PreparationProvider behind R02PreparationAdapter (extractor: none, values come from the answers).
  runtime / executor / observer   R05's facade, named by ``LR_R05_PORTS=package.module:factory``. The factory is called
             with no arguments and returns a dict (or object) with ``runtime`` (open, verify), ``executor`` (execute)
             and ``observer`` (observe) as written in PORT-CONTRACT-R05.md. The judge is RuleEvaluator on that observer.
  registry   R03's own mock rule table (it is not an external module).

Nothing falls back silently: an integration start without R05's ports refuses to run. ``LR_R05_PORTS=mock`` is the
only way to keep R05 as MOCK and it is shown as such in ``/healthz`` ``ports``, so a mixed run can never be mistaken
for a real one.
"""
import importlib
import inspect
import re

from . import contract
from .knowledge import Knowledge
from .r02_adapter import R02PreparationAdapter
from .rule_evaluator import RuleEvaluator
from ..preparation.openai_extractor import OpenAIResponsesExtractor
from ..preparation.provider import PreparationProvider

FACTORY = re.compile(r"^[A-Za-z_][A-Za-z0-9_.]*:[A-Za-z_][A-Za-z0-9_]*$")
REQUIRED = {"runtime": ("open", "verify"), "executor": ("execute",), "observer": ("observe",)}
MOCK_LABELS = {"registry": "mock", "preparer": "mock", "runtime": "mock", "executor": "mock", "judge": "mock"}


class PortHost:
    """What R03 hands to R05's factory: two narrow calls, never the database store or the auth object.

      consume_viewer_grant(grant, access_id, generation)  one-use check of the grant a screen presents to the viewer
      record_cleanup(access_id, generation, outcome, evidence_id=None)  report what became of a session cleanup
      read_approved_asset(access_id, generation, attempt_id, asset_id)  the approved image bytes for that attempt
      record_observation(access_id, generation, attempt_id, observation)  store what an observation saw, get its id
      read_observation(access_id, generation, record_id)  read that stored observation again
    Both are bound to the running server after it is built, so they cannot be used before then.
    """

    def __init__(self):
        self._auth = self._host = self._services = None

    def bind(self, services):
        self._auth, self._host, self._services = services["auth"], services["host"], services

    def _bound(self):
        if self._auth is None:
            raise RuntimeError("the R03 server is not running yet")
        return self._auth

    def consume_viewer_grant(self, grant, access_id, generation):
        return self._bound().consume_viewer_grant(grant, access_id, generation)

    def record_cleanup(self, access_id, generation, outcome, evidence_id=None):
        return self._bound().report_cleanup(access_id, generation, outcome, evidence_id)

    def read_approved_asset(self, access_id, generation, attempt_id, asset_id):
        self._bound()
        return self._host.read_approved_asset(access_id, generation, attempt_id, asset_id)

    def record_observation(self, access_id, generation, attempt_id, observation):
        self._bound()
        return self._host.record_observation(access_id, generation, attempt_id, observation)

    def read_observation(self, access_id, generation, record_id):
        self._bound()
        return self._host.read_observation(access_id, generation, record_id)

    # Narrow R03 <-> R05 retained-auth boundary. Private state bytes and locators never enter a public DTO.
    def save(self, **record):
        self._bound()
        store = self._services.get("auth_state_store")
        if store is None:
            raise RuntimeError("local retained-auth store is not configured")
        return store.save(**record)

    def restore(self, ref, **scope):
        self._bound()
        store = self._services.get("auth_state_store")
        if store is None:
            raise RuntimeError("local retained-auth store is not configured")
        return store.restore(ref, **scope)

    def revoke(self, ref, **scope):
        self._bound()
        store = self._services.get("auth_state_store")
        if store is None:
            raise RuntimeError("local retained-auth store is not configured")
        return store.revoke(ref, **scope)

    def retained_auth_binding(self, access_id, generation, *, effect=True):
        return self._bound().retained_auth_binding(access_id, generation, effect=effect)

    def verify_retained_auth_permission(self, access_id, generation):
        binding = self._bound().retained_auth_binding(access_id, generation, effect=True)
        return self._bound().verify_permit(binding["owner_id"], access_id, generation, effect=True)


class NoExtraction:
    """R02's extractor slot with no model call: every value comes from the instructor's answers."""

    def extract(self, source_text, fields):
        return []


def build_preparer(config=None, *, extractor_opener=None):
    """Build the provider-neutral R02 port; network use occurs only when prepare() is called."""
    config = config or {"provider": "mock"}
    provider = config.get("provider", "mock")
    if provider == "mock":
        extractor = NoExtraction()
    elif provider == "openai-responses":
        if config.get("synthetic_input_confirmed") is not True:
            raise ValueError("OpenAI preparation requires explicit synthetic-input confirmation")
        options = {} if extractor_opener is None else {"opener": extractor_opener}
        extractor = OpenAIResponsesExtractor(config.get("api_key", ""), config.get("model", ""),
                                             config.get("timeout_seconds", 20),
                                             synthetic_input_confirmed=True, **options)
    else:
        raise ValueError("unsupported preparation provider")
    return R02PreparationAdapter(PreparationProvider(contract.catalog(), extractor), Knowledge())


def _part(bundle, name):
    return bundle.get(name) if isinstance(bundle, dict) else getattr(bundle, name, None)


def _takes_host(factory):
    try:
        params = inspect.signature(factory).parameters.values()
    except (TypeError, ValueError):
        return False
    return any(p.kind in (p.POSITIONAL_ONLY, p.POSITIONAL_OR_KEYWORD, p.VAR_POSITIONAL) for p in params)


def load_r05(spec, host):
    """Import and check R05's facade. The error text names the stage and the exception type only (no values).

    A factory that takes an argument receives ``host``; one that takes none is called as before."""
    if not FACTORY.fullmatch(spec or ""):
        raise ValueError("LR_R05_PORTS must be 'mock' or 'package.module:factory'")
    module_name, factory_name = spec.split(":")
    try:
        factory = getattr(importlib.import_module(module_name), factory_name)
        bundle = factory(host) if _takes_host(factory) else factory()
    except Exception as exc:  # noqa: BLE001 - any failure to load means no real port: refuse to start
        raise ValueError(f"cannot load R05 ports ({type(exc).__name__})") from None
    parts = {"viewer_router": _part(bundle, "viewer_router")}  # optional: R05's same-origin Viewer routes
    if parts["viewer_router"] is not None and not callable(parts["viewer_router"]):
        raise ValueError("R05 ports: viewer_router must be callable")
    for name, methods in REQUIRED.items():
        part = _part(bundle, name)
        missing = [m for m in methods if not callable(getattr(part, m, None))]
        if part is None or missing:
            raise ValueError(f"R05 ports: {name} must provide {', '.join(methods)}")
        parts[name] = part
    return parts


def integration_ports(r05_spec, *, preparation_config=None, extractor_opener=None):
    """-> (keyword arguments for build_services, labels shown in /healthz, host to bind after the server is built).
    Raises ValueError, never falls back."""
    host = PortHost()
    preparer = build_preparer(preparation_config, extractor_opener=extractor_opener)
    provider = (preparation_config or {}).get("provider", "mock")
    prep_label = "r02" if provider == "mock" else "r02+openai-responses"
    kwargs, labels = {"preparer": preparer}, {**MOCK_LABELS, "preparer": prep_label}
    if r05_spec != "mock":
        parts = load_r05(r05_spec, host)
        kwargs.update(runtime=parts["runtime"], executor=parts["executor"],
                      evaluator=RuleEvaluator(parts["observer"]),
                      strict_proofs=True)  # a real observation must be one R03 stored for this very attempt
        labels.update(runtime="r05", executor="r05", judge="r03-rule+r05-observation")
        if parts["viewer_router"] is not None:
            kwargs["viewer_router"] = parts["viewer_router"]
            labels["viewer"] = "r05"
    return kwargs, labels, host
