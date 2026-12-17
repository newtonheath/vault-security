# Pass tokens to applications

[Start here](../README.md) | Previous: [Store API tokens](api-tokens.md) | Next: [Use tokens in Python](python.md)

**Outcome:** reference-only files under `~/.config/tokens`, with shell wrappers that deliver the right tokens per command.
**Prerequisites:** [vault setup](vault-setup.md) and [stored API tokens](api-tokens.md).

Start with the [runnable demo](../demo/README.md) if you want to see this without changing your shell configuration. The scripts and configuration templates live there, rather than being duplicated in this guide.

## Layout and safe copying

The demo's [`config/tokens/`](../demo/config/tokens/) is a visible template for `~/.config/tokens`. It contains no real credentials:

```text
~/.config/tokens/
  functions.sh          # Shared environment-cleanup function
  bw_run.py             # Bitwarden launcher, if used
  report.bw.env         # One token, represented by a Bitwarden item UUID
  reporting.bw.env      # Two-token example
  report.op.env         # One token, represented by a 1Password reference
  reporting.op.env      # Two-token example
```

From the repository root, copy only the files you need. These commands skip existing files; inspect and merge existing configuration instead of assuming it was replaced:

```sh
mkdir -p "$HOME/.config/tokens"
chmod 700 "$HOME/.config/tokens"
cp -n demo/config/tokens/functions.sh "$HOME/.config/tokens/"
```

Apply mode `600` to the files you create. Never put real token values into these reference files. References can still reveal service names and account structure, so keep your private copies outside repositories.

## Shared shell helper

Review [`functions.sh`](../demo/config/tokens/functions.sh). It defines `without_tokens`, compatible with bash and zsh, using `env -u NAME` to remove selected inherited tokens.

Add each credential name used in your environment, including aliases an application understands. The supplied list includes the demo variables and example Jira, GitHub, GitLab, OpenAI, and internal-service variables. This is **not** a complete environment scrub.

Load it for the current terminal:

```sh
source "$HOME/.config/tokens/functions.sh"
```

After testing, add that line once to your [shell startup file](vault-setup.md#shell-conventions). Protect your copy:

```sh
chmod 600 "$HOME/.config/tokens/functions.sh"
```

A function handles arguments and errors better than a simple alias. It changes only the launched process's environment, not your parent terminal or already-running applications.

## Bitwarden

The standard Password Manager `bw` CLI has no direct equivalent of `op run --env-file`. Our [`bw_run.py`](../demo/config/tokens/bw_run.py) launcher reads references, retrieves Login Password fields, then starts the application.

Copy the launcher and one reference template:

```sh
cp -n demo/config/tokens/bw_run.py "$HOME/.config/tokens/"
cp -n demo/config/tokens/report.bw.env "$HOME/.config/tokens/"
chmod 600 "$HOME/.config/tokens/bw_run.py" "$HOME/.config/tokens/report.bw.env"
```

Edit the private `report.bw.env` to map the variable your application expects to the intended Login item's UUID. For a Jira report:

```dotenv
JIRA_TOKEN=11111111-1111-4111-8111-111111111111
```

The UUID is a placeholder. The custom format accepts only `NAME=UUID`, blank lines, and full-line comments. It is not a general dotenv parser or shell code. **Never `source` reference files or process them with `eval`.** Only names ending in `_TOKEN` or `_KEY` are accepted; extend the rule deliberately for other credential names.

After [logging in and unlocking `bw`](api-tokens.md#bitwarden):

```sh
without_tokens python3 "$HOME/.config/tokens/bw_run.py" \
  "$HOME/.config/tokens/report.bw.env" -- python3 fetch-jira.py
```

For a reusable wrapper, add to your private `functions.sh`:

```sh
jira_report() {
  # Inject only this report's tokens without exporting them to the parent shell.
  without_tokens python3 "$HOME/.config/tokens/bw_run.py" \
    "$HOME/.config/tokens/report.bw.env" -- python3 fetch-jira.py "$@"
}
```

This assumes `fetch-jira.py` is in the current directory; use an absolute script path if needed.

The launcher resolves every reference before launching, stops on failure, and removes `BW_SESSION` and the listed Bitwarden login secrets from the child's environment. The parent terminal still holds its session, so run `bw lock` and unset `BW_SESSION` when finished.

The [two-token template](../demo/config/tokens/reporting.bw.env) shows a shared file. Reuse it for multiple trusted programs only if **each** needs its full token set.

## 1Password

Copy one reference template:

```sh
cp -n demo/config/tokens/report.op.env "$HOME/.config/tokens/"
chmod 600 "$HOME/.config/tokens/report.op.env"
```

Edit the private file with the application's variable name and a reference copied from your vault. For Jira:

```dotenv
JIRA_TOKEN=op://Work/jira-reporting/credential
```

Launch:

```sh
without_tokens op run --env-file="$HOME/.config/tokens/report.op.env" -- \
  python3 fetch-jira.py
```

`op run` resolves references and provides tokens to that process and descendants, not the parent shell. [Authentication may be cached](vaults/1password.md#understand-authentication-frequency).

The [two-token template](../demo/config/tokens/reporting.op.env) illustrates a shared file. You can also combine files:

```sh
without_tokens op run \
  --env-file="$HOME/.config/tokens/jira.op.env" \
  --env-file="$HOME/.config/tokens/github.op.env" -- python3 combined-report.py
```

Create those private files first, with only their respective token references. The last file wins for duplicate names. File values override inherited values, but inherited credentials absent from the files survive unless removed.

### Example: wrap OpenCode

Create a private `opencode.op.env` with only the references the application genuinely needs. Prefer narrowly scoped, read-only tokens. For **zsh**:

```zsh
opencode() {
  # Resolve the executable, not this function, and start a private server.
  local opencode_bin
  opencode_bin="$(whence -p opencode)"
  if [[ -z "$opencode_bin" ]]; then
    print -u2 "opencode executable not found in PATH"
    return 127
  fi

  without_tokens op run \
    --env-file="$HOME/.config/tokens/opencode.op.env" -- \
    "$opencode_bin" --standalone "$@"
}
```

For **bash**, use `opencode_bin="$(type -P opencode)"`, `[ -z "$opencode_bin" ]`, and `printf '%s\n' "opencode executable not found in PATH" >&2` in the error branch.

- `--standalone` gives OpenCode a private server. A client launch's environment is not a reliable way to replace a pre-existing shared server's credentials.
- Keep output masking enabled. `--no-masking` disables stdout/stderr redaction; add it only for a verified interactive-terminal need and an accepted logging risk.
- Masking is best-effort, not a guarantee. It does not stop the application reading or transmitting a token.
- Every listed token reaches the application. Prefer separate files for different access needs.

## Stronger cleanup and its limits

`env -i` starts from an empty environment and allows selected settings back in. For example:

```sh
env -i HOME="$HOME" PATH="$PATH" TERM="${TERM:-xterm-256color}" \
  LANG="${LANG:-C}" TMPDIR="${TMPDIR:-/tmp}" \
  XDG_RUNTIME_DIR="${XDG_RUNTIME_DIR:-}" \
  DBUS_SESSION_BUS_ADDRESS="${DBUS_SESSION_BUS_ADDRESS:-}" \
  op run --env-file="$HOME/.config/tokens/report.op.env" -- python3 fetch-jira.py
```

Test this for each application. Fedora desktop integration may need session variables; proxies, certificate paths, locale, or GUI apps may need other allowed values. Bitwarden retrieval additionally needs `BW_SESSION`, which its launcher removes before starting the target.

Neither cleanup method sandboxes an application. It can still read your files, try a vault CLI in an authorized session, access an SSH agent, or use stored login credentials. Other processes running as your user may access its environment. For untrusted software, use isolation and avoid sensitive tokens.

Check unexpected vault prompts. Long-running applications and their descendants may retain tokens after vault lock; revocation at the service stops copied tokens.

## Verify

Use the [presence-only demo](../demo/README.md) to test single-token and multi-token injection. Test a denied authorization and a missing item too: the application should not launch. Never debug by dumping `env`, `printenv`, or token values.

## Sources

### Bitwarden

- [Password Manager CLI](https://bitwarden.com/help/cli/)

### 1Password

- [`op run` flags and file precedence](https://www.1password.dev/cli/reference/commands/run/)
- [Environment injection and same-user exposure](https://www.1password.dev/cli/secrets-environment-variables/)

### Applications

- [OpenCode private and shared server modes](https://opencode.ai/docs/cli)
