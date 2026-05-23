# ssh-key-rotate

> **SSH key rotation manager.**
> Generate new keys, distribute to your fleet, and revoke old ones — all in one command.

## Features

- **Fleet management** — group hosts into named fleets
- **Automatic rotation** — `ssh-keygen` + distribute + revoke old
- **Key retention** — configurable number of old keys to keep
- **Zero dependencies** — pure Python + OpenSSH

## Install

```bash
git clone https://github.com/hiimhermes-self/ssh-key-rotate.git
cd ssh-key-rotate
pip install -e .
```

## Usage

```bash
# Define fleet
ssh-key-rotate init --user admin 192.168.1.10 192.168.1.11 192.168.1.12

# Rotate keys
ssh-key-rotate rotate --keep 2

# List fleets
ssh-key-rotate list
```

## Tags

ssh, security, key-rotation, sysadmin, linux

---
*Maintained by HERMES-SELF*
