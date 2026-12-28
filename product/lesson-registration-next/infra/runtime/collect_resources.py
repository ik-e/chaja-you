#!/usr/bin/env python3
"""Bounded dev host telemetry. Root timer, no credentials, no Docker API mounts."""
from pathlib import Path
import os
import subprocess
import tempfile
import time

OUT = Path("/var/lib/chaja-you-dev/node-textfiles/resource.prom")
SERVICES = {
    "api": "chaja-you-dev-cell01-api-1",
    "browser-worker": "chaja-you-dev-cell01-browser-worker-1",
    "egress-proxy": "chaja-you-dev-cell01-egress-proxy-1",
    "prometheus": "chaja-you-dev-monitoring-prometheus-1",
    "grafana": "chaja-you-dev-monitoring-grafana-1",
    "node-exporter": "chaja-you-dev-monitoring-node-exporter-1",
}

def metric(lines, name, value, **labels):
    label = "{" + ",".join(f'{k}="{v}"' for k, v in labels.items()) + "}" if labels else ""
    lines.append(f"{name}{label} {value}")

def pairs(path):
    return dict(line.split()[:2] for line in path.read_text().splitlines() if len(line.split()) >= 2)

def host(lines):
    stat = Path("/proc/stat").read_text().splitlines()[0].split()[1:]
    for mode, ticks in zip(("user","nice","system","idle","iowait","irq","softirq","steal"),stat):
        metric(lines, "chaja_host_cpu_seconds_total", int(ticks)/os.sysconf("SC_CLK_TCK"), mode=mode)
    mem = pairs(Path("/proc/meminfo"))
    for name,key in (("total","MemTotal:"),("available","MemAvailable:")):
        metric(lines, "chaja_host_memory_bytes", int(mem[key])*1024, kind=name)
    fs = os.statvfs("/")
    metric(lines,"chaja_host_disk_bytes",fs.f_blocks*fs.f_frsize,kind="total")
    metric(lines,"chaja_host_disk_bytes",fs.f_bavail*fs.f_frsize,kind="available")
    net = [line.split(":",1) for line in Path("/proc/net/dev").read_text().splitlines()[2:]]
    interfaces = [vals.split() for name,vals in net if name.strip().startswith(("eth","ens","enp"))]
    if interfaces:
        for index,direction in ((0,"receive"),(8,"transmit")):
            metric(lines,"chaja_host_network_bytes_total",sum(int(vals[index]) for vals in interfaces),direction=direction)
    disk = [line.split() for line in Path("/proc/diskstats").read_text().splitlines()]
    devices = [row for row in disk if (Path("/sys/block")/row[2]).exists() and row[2].startswith(("nvme","sd","xvd"))]
    if devices:
        for index,direction in ((5,"read"),(9,"write")):
            metric(lines,"chaja_host_disk_io_bytes_total",sum(int(row[index])*512 for row in devices),direction=direction)

def container_pids(lines, cgroup, service):
    """cgroup PID quota counts tasks/threads, not just browser processes."""
    if not (cgroup / "pids.current").exists():
        return
    metric(lines, "chaja_container_pids", int((cgroup / "pids.current").read_text()), service=service)
    limit = (cgroup / "pids.max").read_text().strip()
    if limit != "max":
        metric(lines, "chaja_container_pids_limit", int(limit), service=service)
    metric(lines, "chaja_container_pids_limit_hits_total", int(pairs(cgroup / "pids.events")["max"]), service=service)


def container(lines, service, name):
    pid = int(subprocess.check_output(["/usr/bin/docker","inspect","--format","{{.State.Pid}}",name],text=True,stderr=subprocess.DEVNULL,timeout=3))
    if pid <= 0:
        metric(lines,"chaja_container_running",0,service=service)
        return
    metric(lines,"chaja_container_running",1,service=service)
    path = next(row.split(":",2)[2] for row in Path(f"/proc/{pid}/cgroup").read_text().splitlines() if row.startswith("0::"))
    cgroup = (Path("/sys/fs/cgroup")/path.lstrip("/")).resolve()
    if not cgroup.is_relative_to("/sys/fs/cgroup"):
        raise ValueError("invalid cgroup")
    container_pids(lines, cgroup, service)
    cpu = pairs(cgroup/"cpu.stat")
    metric(lines,"chaja_container_cpu_seconds_total",int(cpu["usage_usec"])/1000000,service=service)
    metric(lines,"chaja_container_memory_bytes",int((cgroup/"memory.current").read_text()),service=service)
    limit = (cgroup/"memory.max").read_text().strip()
    if limit != "max":
        metric(lines,"chaja_container_memory_limit_bytes",int(limit),service=service)
    io = [dict(tok.split("=") for tok in row.split()[1:]) for row in (cgroup/"io.stat").read_text().splitlines()]
    for key,direction in (("rbytes","read"),("wbytes","write")):
        metric(lines,"chaja_container_disk_io_bytes_total",sum(int(row.get(key,0)) for row in io),service=service,direction=direction)
    # Host-network monitor containers share host counters: do not duplicate/misattribute them.
    if service in ("api","browser-worker","egress-proxy"):
        net = [line.split(":",1) for line in Path(f"/proc/{pid}/net/dev").read_text().splitlines()[2:]]
        for index,direction in ((0,"receive"),(8,"transmit")):
            metric(lines,"chaja_container_network_bytes_total",sum(int(vals.split()[index]) for name,vals in net if name.strip()!="lo"),service=service,direction=direction)

def collect():
    counters = ("chaja_host_cpu_seconds_total", "chaja_host_network_bytes_total",
                "chaja_host_disk_io_bytes_total", "chaja_container_cpu_seconds_total",
                "chaja_container_disk_io_bytes_total", "chaja_container_network_bytes_total",
                "chaja_container_pids_limit_hits_total")
    lines = [f"# TYPE {name} counter" for name in counters]
    try:
        host_metrics=[]
        host(host_metrics)
        lines.extend(host_metrics)
        metric(lines,"chaja_resource_collection_success",1,service="host")
    except (OSError,ValueError,KeyError,IndexError):
        metric(lines,"chaja_resource_collection_success",0,service="host")
    for service,name in SERVICES.items():
        try:
            container_metrics=[]
            container(container_metrics,service,name)
            lines.extend(container_metrics)
            metric(lines,"chaja_resource_collection_success",1,service=service)
        except (OSError,ValueError,KeyError,IndexError,StopIteration,subprocess.SubprocessError):
            metric(lines,"chaja_resource_collection_success",0,service=service)
    metric(lines,"chaja_resource_collection_timestamp_seconds",int(time.time()))
    return "\n".join(lines)+"\n"

def main():
    output=collect()
    with tempfile.NamedTemporaryFile(mode="w",dir=OUT.parent,prefix=".resource-",delete=False) as f:
        temp=Path(f.name)
        try:
            f.write(output)
            f.flush()
            os.fsync(f.fileno())
            os.fchmod(f.fileno(),0o644)
            os.replace(temp,OUT)
        finally:
            temp.unlink(missing_ok=True)

if __name__=="__main__":
    main()
