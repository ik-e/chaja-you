from aws_cdk import App, Stack

app = App(outdir="cdk.out")
Stack(app, "NextBootstrap")
app.synth()
