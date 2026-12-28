"""Offline synthesis only; explicit identity bootstrap, no AWS deployment."""

import os
from pathlib import Path

from aws_cdk import App, BootstraplessSynthesizer
from cell_data import CellDataStack
from cell_ingress import CellIngressStack
from cell_runtime import CellRuntimeStack, build_runtime_bundle
from release_identity import ReleaseIdentityStack

# Every deployment resource is declared directly in CloudFormation. There are
# no CDK file/image assets, so do not require a separate paid bootstrap stack.
app = App(outdir="cdk.out", default_stack_synthesizer=BootstraplessSynthesizer())
origin = os.environ.get("SERVICE_ORIGIN")
data = CellDataStack(app, "DevCell01Data", service_origin=origin, bootstrap=origin is None)
ingress = None
if os.environ.get("SYNTH_INGRESS") == "1":
    ingress = CellIngressStack(app, "DevCell01Ingress")
    ingress.add_stack_dependency(data)
mode = os.environ.get("OIDC_MODE")
provider_arn = os.environ.get("OIDC_PROVIDER_ARN")
if provider_arn and mode != "import":
    raise ValueError("OIDC_PROVIDER_ARN is valid only with OIDC_MODE=import")
if mode == "create":
    identity = ReleaseIdentityStack(app, "DevReleaseIdentity", create_provider=True)
elif mode == "import":
    identity = ReleaseIdentityStack(app, "DevReleaseIdentity", provider_arn=provider_arn)
elif mode is not None:
    raise ValueError("OIDC_MODE must be create or import")
else:
    identity = None
if identity is not None and ingress is not None:
    identity.add_stack_dependency(ingress)
if os.environ.get("SYNTH_RUNTIME") == "1":
    if identity is None:
        raise ValueError("runtime synthesis requires the dev release identity stack")
    runtime = CellRuntimeStack(app, "DevCell01Runtime")
    runtime.add_stack_dependency(data)
    runtime.add_stack_dependency(identity)
app.synth()
if os.environ.get("SYNTH_RUNTIME") == "1":
    sha, content = build_runtime_bundle()
    (Path("cdk.out") / f"runtime-bootstrap-{sha}.tar.gz").write_bytes(content)
