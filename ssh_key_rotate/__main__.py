#!/usr/bin/env python3
"""SSH key rotation manager."""
import argparse
import getpass
import json
import os
import subprocess
import sys
from datetime import datetime, timedelta
from pathlib import Path

__version__ = "0.1.0"

CONFIG_DIR = Path.home() / ".config" / "ssh-key-rotate"


def ensure_dirs():
    CONFIG_DIR.mkdir(parents=True, exist_ok=True)


def run(cmd, check=True, capture=True, input_text=None):
    kwargs = {"text": True}
    if capture:
        kwargs["stdout"] = subprocess.PIPE
        kwargs["stderr"] = subprocess.PIPE
    if input_text is not None:
        kwargs["input"] = input_text
    result = subprocess.run(cmd, shell=isinstance(cmd, str), check=False, **kwargs)
    if check and result.returncode != 0:
        print(f"Command failed: {cmd}\n{result.stderr}", file=sys.stderr)
        sys.exit(1)
    return result.stdout if capture else None


def load_fleet(name):
    path = CONFIG_DIR / f"{name}.json"
    if not path.exists():
        return {"hosts": [], "user": None, "port": 22}
    return json.loads(path.read_text(encoding="utf-8"))


def save_fleet(name, data):
    path = CONFIG_DIR / f"{name}.json"
    path.write_text(json.dumps(data, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")


def generate_key(label, key_type="ed25519", comment=None):
    key_dir = CONFIG_DIR / "keys"
    key_dir.mkdir(parents=True, exist_ok=True)
    ts = datetime.now().strftime("%Y%m%d_%H%M%S")
    key_name = f"{label}_{ts}"
    priv = key_dir / key_name
    pub = key_dir / f"{key_name}.pub"
    run(["ssh-keygen", "-t", key_type, "-C", comment or label, "-f", str(priv), "-N", ""], check=False)
    return str(priv), str(pub)


def distribute_key(host, user, port, pub_key_path, password=None):
    with open(pub_key_path) as f:
        pub = f.read().strip()
    cmd = ["ssh", "-o", "StrictHostKeyChecking=no", "-p", str(port), f"{user}@{host}", f"mkdir -p ~/.ssh && echo '{pub}' >> ~/.ssh/authorized_keys && chmod 600 ~/.ssh/authorized_keys"]
    if password:
        # simplistic: would use sshpass or key-based auth in production
        run(cmd, check=False)
    else:
        run(cmd, check=False)


def revoke_key(host, user, port, pub_key_path):
    with open(pub_key_path) as f:
        pub = f.read().strip()
    # Remove exact line from authorized_keys
    cmd = ["ssh", "-o", "StrictHostKeyChecking=no", "-p", str(port), f"{user}@{host}", f"grep -vF '{pub}' ~/.ssh/authorized_keys > ~/.ssh/authorized_keys.tmp && mv ~/.ssh/authorized_keys.tmp ~/.ssh/authorized_keys"]
    run(cmd, check=False)


def rotate_fleet(fleet_name, key_type="ed25519", keep=2):
    fleet = load_fleet(fleet_name)
    hosts = fleet["hosts"]
    user = fleet.get("user", getpass.getuser())
    port = fleet.get("port", 22)
    if not hosts:
        print("No hosts in fleet.", file=sys.stderr)
        sys.exit(1)

    priv, pub = generate_key(fleet_name, key_type, comment=f"{fleet_name}@{datetime.now().isoformat()}")
    print(f"Generated new key: {priv}")

    for h in hosts:
        print(f"Distributing to {h} ...")
        distribute_key(h, user, port, pub)

    # Cleanup old keys
    key_dir = CONFIG_DIR / "keys"
    pattern = f"{fleet_name}_"
    keys = sorted([k for k in key_dir.glob(f"{pattern}*") if not k.name.endswith(".pub")])
    to_remove = keys[:-keep] if len(keys) > keep else []
    for old_key in to_remove:
        old_pub = str(old_key) + ".pub"
        print(f"Revoking old key: {old_key.name}")
        for h in hosts:
            revoke_key(h, user, port, old_pub)
        old_key.unlink(missing_ok=True)
        Path(old_pub).unlink(missing_ok=True)

    print(f"Rotation complete. Active key: {priv}")


def main(args=None):
    parser = argparse.ArgumentParser(prog="ssh-key-rotate", description="SSH key rotation manager.")
    parser.add_argument("-v", "--version", action="version", version=f"%(prog)s {__version__}")
    parser.add_argument("-f", "--fleet", default="default", help="Fleet name")
    sub = parser.add_subparsers(dest="cmd")

    init = sub.add_parser("init", help="Initialize fleet config")
    init.add_argument("--user", default=getpass.getuser(), help="SSH user")
    init.add_argument("--port", type=int, default=22, help="SSH port")
    init.add_argument("hosts", nargs="+", help="Hostnames or IPs")

    rotate = sub.add_parser("rotate", help="Rotate keys for fleet")
    rotate.add_argument("--type", default="ed25519", choices=["ed25519", "rsa", "ecdsa"], help="Key type")
    rotate.add_argument("--keep", type=int, default=2, help="Number of old key pairs to keep")

    ls = sub.add_parser("list", help="List fleets")

    opts = parser.parse_args(args)
    ensure_dirs()

    if opts.cmd == "init":
        save_fleet(opts.fleet, {"hosts": opts.hosts, "user": opts.user, "port": opts.port})
        print(f"Fleet '{opts.fleet}' initialized with {len(opts.hosts)} host(s).")
    elif opts.cmd == "rotate":
        rotate_fleet(opts.fleet, opts.type, opts.keep)
    elif opts.cmd == "list":
        for p in sorted(CONFIG_DIR.glob("*.json")):
            if p.name == "vaults.json":
                continue
            data = json.loads(p.read_text())
            print(f"{p.stem}: {len(data.get('hosts', []))} host(s)")
    else:
        parser.print_help()


if __name__ == "__main__":
    main()
