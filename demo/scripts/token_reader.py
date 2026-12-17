"""Read a token from a configured vault, otherwise from the environment."""

import os
import shutil
import subprocess
import warnings


def get_token(name):
    # Select explicitly, rather than guessing from installed password managers.
    bw_item = os.environ.get(f"{name}_BW_ITEM")
    op_ref = os.environ.get(f"{name}_OP_REF")
    if bw_item and op_ref:
        raise RuntimeError(f"Configure only one vault provider for {name}")

    command = None
    if bw_item:
        executable = shutil.which("bw")
        if executable:
            command = [executable, "get", "password", bw_item, "--nointeraction"]
    elif op_ref:
        executable = shutil.which("op")
        if executable:
            command = [executable, "read", op_ref]

    # A configured, available provider must succeed; never bypass a refusal.
    if command:
        try:
            response = subprocess.run(
                command, check=True, text=True, stdout=subprocess.PIPE,
                stderr=subprocess.DEVNULL, timeout=120,
            )
        except (OSError, subprocess.SubprocessError):
            raise RuntimeError(
                f"Vault retrieval failed for {name}; check CLI authentication and reference"
            ) from None
        token = response.stdout.rstrip("\r\n")
        if not token:
            raise RuntimeError(f"Vault returned an empty value for {name}")
        return token

    # Injection and raw exports look identical here, so warn without judging origin.
    token = os.environ.get(name)
    if not token:
        raise RuntimeError(f"No usable vault integration or environment value for {name}")
    warnings.warn(
        f"Using {name} from the environment, without direct vault retrieval. "
        "Prefer a per-command vault wrapper over a global export.",
        stacklevel=2,
    )
    return token
