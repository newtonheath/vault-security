# Demo: deliver tokens without printing them

[Guides](../README.md) | [Shell integration](../docs/using-tokens.md) | [Python integration](../docs/python.md)

**Requirements:** Python 3; bash or zsh for shell examples. No Python packages are needed. Vault steps additionally need your configured `bw` or `op` CLI.

Run commands from the **repository root**, not this folder. The scripts make **no network requests**; direct vault retrieval naturally lets its CLI communicate with the vault service.

## What is included

```text
demo/
  scripts/
    report_env.py       # Reports presence of injected variables
    report_direct.py    # Tries direct vault lookup, then allowed environment fallback
    token_reader.py     # Reusable retrieval helper
  config/
    tokens/            # Template for ~/.config/tokens, not an actual home directory
      functions.sh
      bw_run.py
      report.bw.env
      reporting.bw.env
      report.op.env
      reporting.op.env
```

`DEMO_TOKEN` is required. `DEMO_EXTRA_TOKEN` is optional and shows multi-variable injection. Scripts print presence only, never values, hashes, lengths, or vault references.

All checked-in references are placeholders. Use disposable vault items holding **dummy strings**, not production tokens. Keep personalized references in private copies. There is no installer and nothing automatically edits your shell profile or home directory.

## 1. Environment only: no vault needed

This command-scoped dummy value does not persist in the parent shell:

```sh
DEMO_TOKEN=demo-only-not-a-real-secret python3 -B demo/scripts/report_env.py
```

Expected output:

```text
Source: environment (origin unknown)
DEMO_TOKEN: present
DEMO_EXTRA_TOKEN: missing
```

Now demonstrate the Python helper's fallback, explicitly removing direct-lookup configuration for this run:

```sh
env -u DEMO_TOKEN_BW_ITEM -u DEMO_TOKEN_OP_REF \
  DEMO_TOKEN=demo-only-not-a-real-secret \
  python3 -B demo/scripts/report_direct.py
```

Expect `DEMO_TOKEN: present` and an environment-fallback warning on stderr. The warning is intentional: a script cannot tell whether an environment token came from a vault.

## 2. Load the shell helper and prepare private references

Source the helper in the current terminal only:

```sh
source demo/config/tokens/functions.sh
```

To avoid editing tracked templates, create a private temporary directory for your demo reference copies:

```sh
DEMO_CONFIG_DIR="$(mktemp -d "${TMPDIR:-/tmp}/vault-security-demo.XXXXXX")"
cp demo/config/tokens/report*.env "$DEMO_CONFIG_DIR/"
chmod 600 "$DEMO_CONFIG_DIR/"*.env
```

`DEMO_CONFIG_DIR` contains references, not tokens. Review/copy only the product you use if preferred. No home configuration has been changed.

### Bitwarden

1. Complete [Bitwarden setup](../docs/vaults/bitwarden.md) and CLI login.
2. Create a disposable Login item with `demo-only-not-a-real-secret` in its Password field.
3. Replace the placeholder UUID in the **private copy** `$DEMO_CONFIG_DIR/report.bw.env`.
4. Unlock, then run the unchanged environment-only script:

```sh
BW_SESSION="$(bw unlock --raw)" && export BW_SESSION
without_tokens python3 -B demo/config/tokens/bw_run.py \
  "$DEMO_CONFIG_DIR/report.bw.env" -- python3 -B demo/scripts/report_env.py
```

Expect the same presence report as step 1. This script does not know Bitwarden supplied its token. The launcher removes `BW_SESSION` and its listed login secrets from the application's environment, not from your terminal.

For two tokens, create a second disposable Login item and replace both UUIDs in the private `reporting.bw.env`, then:

```sh
without_tokens python3 -B demo/config/tokens/bw_run.py \
  "$DEMO_CONFIG_DIR/reporting.bw.env" -- python3 -B demo/scripts/report_env.py
```

Both variables should be present. This file can serve multiple trusted applications only when they each need both tokens.

### 1Password

1. Complete [1Password setup](../docs/vaults/1password.md).
2. Create a disposable API Credential item holding a dummy token.
3. Copy its actual secret reference into the **private copy** `$DEMO_CONFIG_DIR/report.op.env`.
4. Run the same unchanged script:

```sh
without_tokens op run --env-file="$DEMO_CONFIG_DIR/report.op.env" -- \
  python3 -B demo/scripts/report_env.py
```

For two tokens, create a second dummy item, update both references in private `reporting.op.env`, then:

```sh
without_tokens op run --env-file="$DEMO_CONFIG_DIR/reporting.op.env" -- \
  python3 -B demo/scripts/report_env.py
```

Both variables should be present. Masking stays enabled, though the scripts never print token values.

## 3. Retrieve directly from Python

The direct report uses [`token_reader.py`](scripts/token_reader.py). Configure **only one** provider. The references below are placeholders; use your disposable item's real reference.

### Bitwarden

With the CLI unlocked:

```sh
env -u DEMO_TOKEN_OP_REF -u DEMO_TOKEN \
  DEMO_TOKEN_BW_ITEM=11111111-1111-4111-8111-111111111111 \
  python3 -B demo/scripts/report_direct.py
```

### 1Password

```sh
env -u DEMO_TOKEN_BW_ITEM -u DEMO_TOKEN \
  DEMO_TOKEN_OP_REF='op://Demo/demo-token/credential' \
  python3 -B demo/scripts/report_direct.py
```

Both paths should print `DEMO_TOKEN: present` without an environment-fallback warning. A missing CLI permits environment fallback if a value exists. An installed CLI's retrieval failure does not.

## 4. Demonstrate the failure cases

- `without_tokens python3 -B demo/scripts/report_env.py` reports missing and exits nonzero.
- Use a nonexistent disposable item reference: the wrapper/direct report should fail without revealing secret output.
- Cancel a vault prompt, if one appears: the application should not run. Remember [authorization may be cached](../docs/vaults/1password.md#understand-authentication-frequency).
- Configure both `DEMO_TOKEN_BW_ITEM` and `DEMO_TOKEN_OP_REF`: direct lookup should fail rather than guess.
- Set a dummy `DEMO_TOKEN` in the parent shell, then run `without_tokens` with a disposable vault reference. The child should receive the vault value, while the parent remains unchanged. The tests verify this without printing either value.

## 5. Optional: copy the pattern to your real configuration

Follow [safe copying and per-app setup](../docs/using-tokens.md). `demo/config/tokens/` is the source template for `~/.config/tokens`; it is not automatically installed.

Copy only the files you use, skip existing files, and review them before adding `source "$HOME/.config/tokens/functions.sh"` to a shell profile. Keep `token_reader.py` beside your application, not in the reference-file directory.

Use real app-specific variable names and narrow token scopes when moving beyond dummy values. These wrappers reduce exposure but do not sandbox the application or stop access through an already-authorized vault session.

## Finish and test

For Bitwarden:

```sh
bw lock
unset BW_SESSION
```

Lock your vault when finished. Remove disposable items and the temporary reference directory manually when no longer needed. Do not remove or replace an existing `~/.config/tokens` directory.

The automated tests use fake CLIs on an isolated `PATH`; they never authenticate to your real vault:

```sh
python3 -B -m unittest discover -s tests -v
```
