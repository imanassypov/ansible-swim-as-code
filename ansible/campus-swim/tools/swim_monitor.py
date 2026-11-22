#!/usr/bin/env python3
"""Record switch-local state during a SWIM run, for comparison with Catalyst Center.

Polls each device on its own thread, every --interval seconds:
  ping        ICMP reply from the management address
  ssh_port    TCP 22 accepts a connection
  login       SSH login and CLI session succeed (and how long that took)
  version     running IOS-XE version, uptime, last reload reason
  install     package state from `show install summary` (C, U, I, D) and
              whether the auto-abort timer is running

Each sample goes to samples.csv. When anything except uptime and timings changes,
the change is written to transitions.log and printed, so the log reads as
"reachable -> ping lost -> port 22 open -> login ok on 17.15.03 U -> C". All
times are UTC to line up with Catalyst Center tasks.

Credentials are never stored here: the CLI username and password are read at
start-up from the campus-evpn vault (ansible-vault view, using
ANSIBLE_VAULT_PASSWORD_FILE) unless SWIM_MON_USER / SWIM_MON_PASSWORD are set.

Run it from the script server alongside the playbook, and stop it with Ctrl-C:
  ~/tecops-venv/bin/python tools/swim_monitor.py 198.18.1.105 198.18.1.106
"""

import argparse
import csv
import datetime as dt
import os
import re
import socket
import subprocess
import sys
import threading
import time
from pathlib import Path

import paramiko
import yaml

REPO = Path(__file__).resolve().parents[3]
VAULT = REPO / "ansible/campus-evpn/vaults/device_credentials.yml"
MODEL = REPO / "data-models/catalyst-center/device-credentials.yaml"
COMMANDS = [
    "show clock",
    "show version | include Cisco IOS XE Software|uptime is|Last reload reason",
    "show install summary",
]
FIELDS = [
    "time_utc", "host", "ping", "ssh_port", "login", "login_s",
    "version", "uptime", "reload_reason", "install", "auto_abort", "device_clock", "error",
]
# Fields whose change counts as a state transition. auto_abort is reduced to
# on/off first, because its text includes a countdown that changes every poll.
STATE = ["ping", "ssh_port", "login", "version", "install", "abort_on", "reload_reason"]


def now():
    return dt.datetime.now(dt.timezone.utc)


def load_credentials():
    user = os.environ.get("SWIM_MON_USER")
    password = os.environ.get("SWIM_MON_PASSWORD")
    enable = os.environ.get("SWIM_MON_ENABLE")
    if not (user and password):
        secrets = yaml.safe_load(subprocess.run(
            ["ansible-vault", "view", str(VAULT)], check=True, capture_output=True, text=True,
        ).stdout)["catc_device_credential_secrets"]["cli_credential"]
        password = password or secrets["password"]
        enable = enable or secrets.get("enable_password")
        if not user:
            creds = yaml.safe_load(MODEL.read_text())["catalyst_center"]["device_credentials"]
            user = creds[0]["cli_credential"]["username"]
    return user, password, enable


def ping(host):
    return subprocess.run(["ping", "-c", "1", "-W", "1", host],
                          capture_output=True).returncode == 0


def port_open(host, port=22, timeout=3):
    try:
        with socket.create_connection((host, port), timeout=timeout):
            return True
    except OSError:
        return False


def read_until_prompt(chan, timeout):
    buf, end = "", time.time() + timeout
    while time.time() < end:
        if chan.recv_ready():
            buf += chan.recv(65535).decode(errors="replace")
            if re.search(r"[\w.\-]+[>#]\s*$", buf):
                return buf
        else:
            time.sleep(0.2)
    raise TimeoutError("no CLI prompt")


def run_cli(host, user, password, enable, timeout):
    client = paramiko.SSHClient()
    client.set_missing_host_key_policy(paramiko.AutoAddPolicy())
    try:
        client.connect(host, username=user, password=password, timeout=timeout,
                       banner_timeout=timeout, auth_timeout=timeout,
                       look_for_keys=False, allow_agent=False)
        chan = client.invoke_shell(width=250)
        prompt = read_until_prompt(chan, timeout)
        if prompt.rstrip().endswith(">") and enable:
            chan.send("enable\n")
            time.sleep(0.5)
            chan.send(enable + "\n")
            read_until_prompt(chan, timeout)
        chan.send("terminal length 0\n")
        read_until_prompt(chan, timeout)
        out = {}
        for cmd in COMMANDS:
            chan.send(cmd + "\n")
            out[cmd] = read_until_prompt(chan, timeout)
        return out
    finally:
        client.close()


def parse(out):
    ver = out[COMMANDS[1]]
    inst = out[COMMANDS[2]]
    states = sorted(set(re.findall(r"(?m)^\S+\s+([CUID])\s+\S", inst)))
    abort = re.search(r"Auto abort timer: (.*)", inst)
    return {
        "version": (re.search(r"Version (\S+)", ver) or [None, ""])[1],
        "uptime": (re.search(r"uptime is (.+)", ver) or [None, ""])[1].strip(),
        "reload_reason": (re.search(r"Last reload reason: (.+)", ver) or [None, ""])[1].strip(),
        "install": "/".join(states),
        "auto_abort": abort[1].strip() if abort else "",
        "device_clock": (re.search(r"\*?(\d\d:\d\d:\d\d\.\d+ \S+ .+)", out[COMMANDS[0]]) or [None, ""])[1].strip(),
    }


def summary(s):
    if not s["ping"]:
        return "DOWN (no ping)"
    if not s["ssh_port"]:
        return "ping ok, SSH port closed"
    if not s["login"]:
        return f"SSH port open, login failed ({s['error']})"
    abort = "abort timer ON" if s["auto_abort"].startswith("active") else "abort timer off"
    return f"UP {s['version']} install={s['install']} {abort} uptime={s['uptime']}"


def monitor(host, args, creds, writer, lock, log, stop):
    last = None
    while not stop.is_set():
        start = time.time()
        s = dict.fromkeys(FIELDS, "")
        s.update(time_utc=now().isoformat(timespec="seconds"), host=host,
                 ping=ping(host), ssh_port=port_open(host), login=False)
        if s["ssh_port"]:
            t0 = time.time()
            try:
                s.update(parse(run_cli(host, *creds, timeout=args.timeout)))
                s["login"] = True
                s["login_s"] = round(time.time() - t0, 1)
            except Exception as exc:  # noqa: BLE001 — every failure is data here
                s["error"] = f"{type(exc).__name__}: {exc}"[:120]
        state = tuple(s["auto_abort"].startswith("active") if k == "abort_on" else s[k] for k in STATE)
        with lock:
            writer.writerow(s)
            args.samples_fh.flush()
            if state != last:
                line = f"{s['time_utc']} {host:<15} {summary(s)}"
                if s["reload_reason"] and (last is None or s["reload_reason"] != last[-1]):
                    line += f" | last reload: {s['reload_reason']}"
                print(line, flush=True)
                log.write(line + "\n")
                log.flush()
                last = state
        stop.wait(max(0.0, args.interval - (time.time() - start)))


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("hosts", nargs="*", default=["198.18.1.105", "198.18.1.106"])
    p.add_argument("--interval", type=float, default=10, help="seconds between polls per device (default 10)")
    p.add_argument("--timeout", type=float, default=20, help="SSH/CLI timeout in seconds (default 20)")
    p.add_argument("--out", default=None, help="output directory (default ~/swim-monitor/<UTC timestamp>)")
    args = p.parse_args()

    out = Path(args.out or Path.home() / "swim-monitor" / now().strftime("%Y%m%dT%H%M%SZ"))
    out.mkdir(parents=True, exist_ok=True)
    creds = load_credentials()
    print(f"Monitoring {', '.join(args.hosts)} every {args.interval:g}s as {creds[0]}; writing to {out}",
          flush=True)

    lock, stop = threading.Lock(), threading.Event()
    with open(out / "samples.csv", "w", newline="") as samples, open(out / "transitions.log", "w") as log:
        args.samples_fh = samples
        writer = csv.DictWriter(samples, fieldnames=FIELDS)
        writer.writeheader()
        threads = [threading.Thread(target=monitor, args=(h, args, creds, writer, lock, log, stop), daemon=True)
                   for h in args.hosts]
        for t in threads:
            t.start()
        try:
            while any(t.is_alive() for t in threads):
                time.sleep(1)
        except KeyboardInterrupt:
            print("\nStopping…", flush=True)
            stop.set()
            for t in threads:
                t.join(timeout=args.timeout + 5)
    print(f"Samples: {out / 'samples.csv'}\nTransitions: {out / 'transitions.log'}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
