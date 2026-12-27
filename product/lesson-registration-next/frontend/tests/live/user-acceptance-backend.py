"""Isolated user acceptance: actual runtime composition, PostgreSQL, S3, only synthetic Google proof."""
import base64, os, secrets, sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[3]/"backend"))
import boto3, uvicorn
from botocore.config import Config
from fastapi import Request
from app.main import create_runtime_app
from app.adapters.platform_seed import seed_all
from app.adapters.postgres import PostgresSettings, PostgresUnitOfWorkFactory
from app.ports.google_proof import GoogleProofResult, ProofStatus
ORIGIN=os.environ["LIVE_ORIGIN"]
DSN=os.environ["LIVE_DSN"]
assert "dbname=acceptance_20261227" in DSN and "port=15439" in DSN
assert ORIGIN.startswith("https://localhost:")
state={"sub":"acceptance-"+secrets.token_hex(8)}
class Google:
    def verify(self,credential,audience,nonce=None):
        ok=credential=="mock-credential"
        return GoogleProofResult(ProofStatus.VALID if ok else ProofStatus.INVALID,state["sub"] if ok else None)
os.environ["AWS_ACCESS_KEY_ID"]="test"; os.environ["AWS_SECRET_ACCESS_KEY"]="test"
bucket="chajayou-acceptance-"+secrets.token_hex(8)
endpoint="http://127.0.0.1:19001"
s3=boto3.client("s3",region_name="us-east-1",endpoint_url=endpoint,config=Config(signature_version="s3v4",s3={"addressing_style":"path"}))
s3.create_bucket(Bucket=bucket)
s3.put_bucket_versioning(Bucket=bucket,VersioningConfiguration={"Status":"Enabled"})
s3.put_bucket_cors(Bucket=bucket,CORSConfiguration={"CORSRules":[{"AllowedOrigins":[ORIGIN],"AllowedMethods":["POST","GET","HEAD"],"AllowedHeaders":["*"],"ExposeHeaders":["ETag","x-amz-version-id"],"MaxAgeSeconds":300}]})
factory=PostgresUnitOfWorkFactory(PostgresSettings.from_env({"DB_DSN":DSN}))
results=seed_all(factory)
assert all(x in ("inserted","unchanged") for x in results.values())
app=create_runtime_app({"DB_DSN":DSN,"TRUSTED_ORIGINS":ORIGIN,"SESSION_SECRET":base64.b64encode(os.urandom(48)).decode(),"GOOGLE_CLIENT_ID":"mock-client","CONSENT_POLICY_VERSION":"acceptance-test-v1","AI_TRANSFER_POLICY_VERSION":"ai-test-v1","EXTERNAL_EXECUTION_ENABLED":"false","REFERENCE_OBSERVATION_ENABLED":"false","MATERIALS_BASE_URL":ORIGIN,"UPLOAD_GRANT_BUDGET_BYTES":"20000000","S3_BUCKET":bucket,"AWS_REGION":"us-east-1","S3_ENDPOINT_URL":endpoint,"S3_PUBLIC_ENDPOINT_URL":endpoint})
app.state.services.google_verifier=Google()
@app.post("/__live/set")
async def live_set(request:Request):
    body=await request.json()
    if "sub" in body:
        assert body["sub"].startswith("acceptance-")
        state["sub"]=body["sub"]
    return {"bucket":bucket,"origin":ORIGIN,"platforms":len(results)}
if __name__=="__main__":
    uvicorn.run(app,host="127.0.0.1",port=int(os.environ["LIVE_PORT"]),log_level="warning")
