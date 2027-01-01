#!/usr/bin/env python3
"""Private, authenticated and bounded Alertmanager webhook -> fixed SNS topic."""
import hashlib
import hmac
import json
import logging
import os
import re
import shutil
import sqlite3
from contextlib import closing
import subprocess
import time
from http.server import BaseHTTPRequestHandler, HTTPServer
from pathlib import Path

TOPIC = "arn:aws:sns:ap-northeast-2:683444362130:chaja-you-dev-alerts"
NAMES = {
    "BackendMetricsUnavailable", "APIErrorRatioHigh", "TelemetryFailure",
    "ResourceCollectorUnavailable", "ResourceCollectionFailed",
    "RootDiskCapacityWarning", "RootDiskCapacityCritical",
    "APIShortCRUDLatencyHigh", "HostMemoryLow", "OperationsReportUnavailable",
    "AITokenReservationNearCapacity", "ContainerPIDCapacityHigh", "ContainerPIDLimitRefused",
    "BrowserObservationUnavailable", "BrowserCapacityReached",
    "APISecurityResponseSpike", "ExternalPlatformResponseProblem",
    "DispatchWaitP95High", "DispatchOldestPendingHigh", "NewUnknownExternalEffect",
    "NewProfilePurgeUnconfirmed", "AIDevelopmentBudgetNearCutoff",
    "AIDevelopmentBudgetCutoffReached", "AIDevelopmentBudgetReconciliationRequired",
    "AIDevelopmentBudgetObservationUnavailable",
}
EXTERNAL_PLATFORMS = {"kmong", "soomgo", "prompie", "hiphopplaya"}
MAX_BODY = 32768
DEDUP_SECONDS = 1200
WINDOW_SECONDS = 600
MAX_PER_WINDOW = 6
MAX_ATTEMPTS = 3
LOGGER = logging.getLogger(__name__)

def normalize(payload):
    if not isinstance(payload,dict):
        raise ValueError("invalid body")
    status=payload.get("status")
    group=payload.get("groupLabels")
    alerts=payload.get("alerts")
    if status not in ("firing","resolved") or not isinstance(group,dict) or not isinstance(alerts,list) or not 1<=len(alerts)<=16:
        raise ValueError("invalid group")
    name,severity=group.get("alertname"),group.get("severity")
    if name not in NAMES or severity not in ("warning","critical"):
        raise ValueError("unsupported alert")
    platform = group.get("platform") if name == "ExternalPlatformResponseProblem" else None
    if name == "ExternalPlatformResponseProblem" and platform not in EXTERNAL_PLATFORMS:
        raise ValueError("unsupported platform alert")
    fingerprints=[]
    for alert in alerts:
        if not isinstance(alert,dict) or not isinstance(alert.get("labels"),dict):
            raise ValueError("invalid alert")
        labels=alert["labels"]
        if (labels.get("alertname")!=name or labels.get("severity")!=severity
                or (platform is not None and labels.get("platform")!=platform)):
            raise ValueError("inconsistent group")
        fp=alert.get("fingerprint")
        if not isinstance(fp,str) or not re.fullmatch("[a-fA-F0-9]{16}",fp):
            raise ValueError("invalid fingerprint")
        fingerprints.append(fp.lower())
    identity = [name,severity,status,sorted(set(fingerprints))]
    if platform is not None:
        identity.append(platform)
    key=hashlib.sha256(json.dumps(identity).encode()).hexdigest()
    # Never interpolate caller-supplied annotations, labels (other than allowlisted values), URLs or identifiers.
    message=f"Chaja-you DevCell01: {name} | {severity} | {status} | {len(set(fingerprints))} alert(s). Check private operational dashboard."
    if platform is not None:
        message += f" Platform: {platform}."
    if name in {"NewUnknownExternalEffect", "NewProfilePurgeUnconfirmed"} and status == "resolved":
        message += " Recent incident window elapsed; underlying effect or purge is NOT confirmed resolved."
    return key,message

def publish(message):
    result=subprocess.run(
        [shutil.which("aws",path="/usr/local/bin:/usr/bin") or "/usr/bin/aws","sns","publish","--region","ap-northeast-2",
         "--topic-arn",TOPIC,"--subject","Chaja-you DevCell01 monitoring",
         "--message",message,"--cli-connect-timeout","4","--cli-read-timeout","7",
         "--no-cli-pager"],
        stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL,timeout=15,check=False,
    )
    return result.returncode==0

def handle(db,payload,now=None,send=publish):
    key,message=normalize(payload)
    name = payload["groupLabels"]["alertname"]
    phase = payload["status"]
    def report(result):
        LOGGER.info("alert_delivery name=%s phase=%s result=%s", name, phase, result)
    now=int(time.time() if now is None else now)
    with closing(sqlite3.connect(db)) as c, c:
        c.execute("CREATE TABLE IF NOT EXISTS attempts (event TEXT, at INTEGER, success INTEGER)")
        c.execute("DELETE FROM attempts WHERE at < ?",(now-86400,))
        if c.execute("SELECT 1 FROM attempts WHERE event=? AND success=1 AND at>=?",(key,now-DEDUP_SECONDS)).fetchone():
            report("deduplicated")
            return 200
        if c.execute("SELECT count(*) FROM attempts WHERE event=? AND at>=?",(key,now-WINDOW_SECONDS)).fetchone()[0]>=MAX_ATTEMPTS:
            report("rate_limited")
            return 429
        if c.execute("SELECT count(*) FROM attempts WHERE at>=?",(now-WINDOW_SECONDS,)).fetchone()[0]>=MAX_PER_WINDOW:
            report("rate_limited")
            return 429
        row=c.execute("INSERT INTO attempts VALUES (?, ?, 0)",(key,now)).lastrowid
    try:
        ok=send(message)
    except (OSError,subprocess.SubprocessError):
        ok=False
    if not ok:
        report("publish_unconfirmed")
        return 503
    with closing(sqlite3.connect(db)) as c, c:
        c.execute("UPDATE attempts SET success=1 WHERE rowid=?",(row,))
    report("sns_accepted")
    return 200

class Handler(BaseHTTPRequestHandler):
    def log_message(self,*args):
        pass
    def reply(self,status):
        self.send_response(status)
        self.send_header("Content-Length","0")
        self.end_headers()
    def setup(self):
        super().setup()
        self.connection.settimeout(5)
    def do_GET(self):
        self.reply(200 if self.path == "/health" else 404)
    def do_POST(self):
        if self.path!="/alerts":
            self.reply(404); return
        authorization=self.headers.get("Authorization","")
        if not authorization.isascii() or not hmac.compare_digest(authorization,f"Bearer {self.server.token}"):
            self.reply(401); return
        try:
            length=int(self.headers.get("Content-Length","0"))
            if not 1<=length<=MAX_BODY:
                self.reply(413); return
            data=json.loads(self.rfile.read(length))
            self.reply(handle(self.server.db,data))
        except (ValueError,UnicodeError,TypeError):
            LOGGER.warning("alert_delivery result=invalid_payload")
            self.reply(400)
        except sqlite3.Error:
            LOGGER.error("alert_delivery result=state_unavailable")
            self.reply(503)

def main():
    logging.basicConfig(level=logging.INFO, format="%(message)s")
    token=(Path(os.environ["CREDENTIALS_DIRECTORY"])/"webhook").read_text().strip()
    if not 32<=len(token)<=128:
        raise RuntimeError("invalid webhook token")
    server=HTTPServer(("127.0.0.1",9193),Handler)
    server.token=token
    server.db=Path(os.environ["STATE_DIRECTORY"])/"attempts.sqlite3"
    server.serve_forever()

if __name__=="__main__":
    main()
