# Retrieve tokens in your own Python scripts

[Start here](../README.md) | Previous: [Pass tokens to applications](using-tokens.md) | Next: [Try the demo](../demo/README.md)

**Outcome:** a script that accepts injected tokens or retrieves directly from a chosen vault, with a visible environment fallback.
**Prerequisites:** Python 3, [stored tokens](api-tokens.md), and the selected vault's CLI for direct retrieval.

## Choose the simplest integration

1. **Environment injection:** use a [shell wrapper](using-tokens.md); Python reads `os.environ["JIRA_TOKEN"]`. The script does not need to know which vault supplied it.
2. **Direct retrieval:** Python invokes a selected vault CLI, then falls back to an environment value if direct retrieval is not configured or the selected CLI is absent.

The runnable [`token_reader.py`](../demo/scripts/token_reader.py) implements the second approach. It uses only the standard library. Copy it beside your own script, then:

```python
from token_reader import get_token

token = get_token("JIRA_TOKEN")
```

Merely detecting an installed CLI cannot tell us which account or item to use. Select it through a **non-secret reference**, one provider per token.

| Configuration | Behavior |
| --- | --- |
| One reference configured and its CLI installed | Retrieve from that vault first |
| No reference configured, or selected CLI absent | Read the raw environment value, with a warning |
| Installed CLI denies, cancels, times out, or otherwise fails retrieval | Stop, without falling back |
| Both provider references configured | Stop and request one provider |
| No usable value anywhere | Stop with a non-secret error |

The warning cannot distinguish a token injected by a vault from an unsafe global export. They look identical inside Python.

## Bitwarden

Use the UUID of a Login item whose Password field holds the token:

```sh
export JIRA_TOKEN_BW_ITEM=11111111-1111-4111-8111-111111111111
BW_SESSION="$(bw unlock --raw)" && export BW_SESSION
python3 fetch-jira.py
```

Replace the placeholder UUID and [log in first](api-tokens.md#bitwarden). The helper uses the CLI session; it does not turn desktop Touch ID into CLI biometric unlock.

If a shell launcher already injects `JIRA_TOKEN`, omit `JIRA_TOKEN_BW_ITEM` to avoid another lookup. End the vault session with `bw lock` and unset `BW_SESSION` when finished.

## 1Password

Use a reference copied from the token field:

```sh
export JIRA_TOKEN_OP_REF='op://Work/jira-reporting/credential'
python3 fetch-jira.py
```

The helper calls `op read`. Authentication follows [desktop integration policy](vaults/1password.md#understand-authentication-frequency), not a mandatory prompt per Python call.

When using `op run` instead, omit `JIRA_TOKEN_OP_REF` to avoid a redundant lookup.

## Adapt an existing script

For Jira:

```python
import os
from token_reader import get_token

JIRA_URL = os.environ["JIRA_URL"].rstrip("/")
JIRA_EMAIL = os.environ["JIRA_EMAIL"]
JIRA_TOKEN = get_token("JIRA_TOKEN")
```

Keep the token in a local variable. Do not print it, include it in exceptions or URLs, or globally set it in `os.environ` merely for convenience.

Use the service's required authorization header and HTTPS with certificate verification. Basic authentication, bearer tokens, and GitLab token headers are not interchangeable.

With direct Bitwarden retrieval, Python initially inherits `BW_SESSION`. Give child processes an explicit environment excluding it and any tokens they do not need. Direct retrieval reduces inheritance; it does not protect memory from a compromised host.

## No password manager configured

The helper accepts a nonempty `JIRA_TOKEN` with a warning. For a one-off manual test without literal token values in history, use hidden input in a subshell.

**bash:**

```bash
(
  IFS= read -r -s -p 'Jira token: ' JIRA_TOKEN
  printf '\n'
  export JIRA_TOKEN
  python3 fetch-jira.py
)
```

**zsh:**

```zsh
(
  IFS= read -r -s 'JIRA_TOKEN?Jira token: '
  printf '\n'
  export JIRA_TOKEN
  python3 fetch-jira.py
)
```

These assume neither provider reference is set. The subshell prevents the export persisting in the parent terminal; the token still exists in Python's environment. This is a compatibility fallback, not vault-equivalent storage.

Do not normally store plaintext tokens in `.env` files. If a legacy tool requires one, document the exception, use mode `600`, keep it outside repositories and synced folders, and choose a scoped, short-lived token. `.gitignore` is not access control and cannot undo an earlier commit.

## Try and test

The [demo](../demo/README.md) demonstrates injection, direct lookup, and fallback without making network requests or printing tokens.

The helper suppresses CLI stderr and converts errors into non-secret messages. Diagnose account/unlock/reference problems using the [vault setup](vault-setup.md) and [token retrieval](api-tokens.md) checks, never by logging raw secret output.
