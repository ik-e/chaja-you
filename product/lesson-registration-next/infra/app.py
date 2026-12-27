"""Offline synthesis only; explicit identity bootstrap, no AWS deployment."""

import os

from aws_cdk import App
from cell_data import CellDataStack
from cell_ingress import CellIngressStack
from cell_runtime import CellRuntimeStack
from release_identity import ReleaseIdentityStack

app = App(outdir="cdk.out")
origin = os.environ.get("SERVICE_ORIGIN")
CellDataStack(app, "DevCell01Data", service_origin=origin, bootstrap=origin is None)
mode = os.environ.get("OIDC_MODE")
provider_arn = os.environ.get("OIDC_PROVIDER_ARN")
if provider_arn and mode != "import":
    raise ValueError("OIDC_PROVIDER_ARN is valid only with OIDC_MODE=import")
if mode == "create":
    ReleaseIdentityStack(app, "DevReleaseIdentity", create_provider=True)
elif mode == "import":
    ReleaseIdentityStack(app, "DevReleaseIdentity", provider_arn=provider_arn)
elif mode is not None:
    raise ValueError("OIDC_MODE must be create or import")
if os.environ.get("SYNTH_INGRESS") == "1":
    CellIngressStack(app, "DevCell01Ingress")
if os.environ.get("SYNTH_RUNTIME") == "1":
    CellRuntimeStack(app, "DevCell01Runtime")
app.synth()
