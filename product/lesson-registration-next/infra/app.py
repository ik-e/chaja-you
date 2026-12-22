"""Offline synthesis only; no AWS deployment performed by this entrypoint."""
import os
from aws_cdk import App
from cell_data import CellDataStack

app = App(outdir="cdk.out")
CellDataStack(app, "Cell01Data", service_origin=os.environ.get("SERVICE_ORIGIN", "https://example.invalid"))
app.synth()
