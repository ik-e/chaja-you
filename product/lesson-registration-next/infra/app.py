"""Offline synthesis only; explicit identity bootstrap, no AWS deployment."""
import os
from aws_cdk import App
from cell_data import CellDataStack
from release_identity import ReleaseIdentityStack

app = App(outdir="cdk.out")
origin = os.environ.get("SERVICE_ORIGIN")
CellDataStack(app, "Cell01Data", service_origin=origin, bootstrap=origin is None)
mode = os.environ.get("OIDC_MODE")
if mode == "create":
    ReleaseIdentityStack(app, "ReleaseIdentity", create_provider=True)
elif mode == "import":
    ReleaseIdentityStack(app, "ReleaseIdentity", provider_arn=os.environ.get("OIDC_PROVIDER_ARN"))
elif mode is not None:
    raise ValueError("OIDC_MODE must be create or import")
app.synth()
