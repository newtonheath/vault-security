#!/usr/bin/env python3
"""Inject Bitwarden Login passwords from a NAME=UUID reference file."""

import os
from pathlib import Path
import re
import shutil
import subprocess
import sys
from uuid import UUID


def read_refs(path):
    # Parse references as text, never as executable shell configuration.
    refs = {}
    for number, line in enumerate(Path(path).read_text(encoding="utf-8").splitlines(), 1):
        line = line.strip()
        if not line or line.startswith("#"):
            continue
        name, separator, item = line.partition("=")
        if not separator or not re.fullmatch(r"[A-Z][A-Z0-9_]*", name):
            raise ValueError(f"Invalid variable at line {number}")
        if name in refs or not name.endswith(("_TOKEN", "_KEY")):
            raise ValueError(f"Duplicate or unsupported variable at line {number}")
        refs[name] = str(UUID(item))
    if not refs:
        raise ValueError("Reference file is empty")
    return refs


def main():
    # Resolve every secret before launching anything; failures stop the launch.
    if len(sys.argv) < 4 or sys.argv[2] != "--":
        raise ValueError("Usage: bw_run.py REFERENCES -- COMMAND [ARG ...]")
    bw = shutil.which("bw")
    if not bw or not os.environ.get("BW_SESSION"):
        raise ValueError("Install bw and unlock its CLI session first")
    tokens = {}
    for name, item in read_refs(sys.argv[1]).items():
        response = subprocess.run(
            [bw, "get", "password", item, "--nointeraction"],
            check=True, text=True, stdout=subprocess.PIPE,
            stderr=subprocess.DEVNULL, timeout=120,
        )
        token = response.stdout.rstrip("\r\n")
        if not token:
            raise ValueError(f"Empty token for {name}")
        tokens[name] = token

    # Do not give the launched app the Bitwarden vault session or login secrets.
    child_env = os.environ.copy()
    for name in ("BW_SESSION", "BW_CLIENTID", "BW_CLIENTSECRET", "BW_PASSWORD"):
        child_env.pop(name, None)
    child_env.update(tokens)
    os.execvpe(sys.argv[3], sys.argv[3:], child_env)


if __name__ == "__main__":
    try:
        main()
    except (ValueError, OSError, subprocess.SubprocessError):
        sys.exit("Bitwarden launch failed; check CLI unlock, references, and command.")
