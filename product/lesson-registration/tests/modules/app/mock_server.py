"""Explicit synthetic-provider launcher for local UI/API integration preparation."""
import argparse
import pathlib
import sys

ROOT = pathlib.Path(__file__).resolve().parents[3]
sys.path[:0] = [str(ROOT), str(ROOT / "src")]

from contracts.interfaces import Providers
from lesson_registration.app.coordinator import Coordinator
from lesson_registration.app.gateway import StoreGateway
from lesson_registration.app.knowledge import Knowledge
from lesson_registration.app.result import ResultEvaluator
from lesson_registration.app.service import serve
from tests.pg_support import temporary_store
from support import GatewayRuntime, SchemaPrep


def compose(store, platform):
    runtime = GatewayRuntime(platform)
    runtime.gateway = StoreGateway(store)
    providers = Providers(Knowledge(), SchemaPrep(platform), runtime, ResultEvaluator())
    return Coordinator(store, providers=providers)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--platform", choices=("kmong", "soomgo"), required=True)
    parser.add_argument("--origin", action="append", default=[], help="exact UI origin; repeatable")
    args = parser.parse_args()
    with temporary_store() as store:
        serve(compose(store, args.platform),
              dev_owner_header=True, allowed_origins=tuple(args.origin))


if __name__ == "__main__":
    main()
