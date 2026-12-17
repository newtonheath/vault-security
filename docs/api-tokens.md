# Create and store API tokens

[Start here](../README.md) | Previous: [SSH keys](ssh.md) | Next: [Pass tokens to applications](using-tokens.md)

**Outcome:** scoped API tokens stored in a vault, with references ready for applications.
**Prerequisites:** complete [vault setup](vault-setup.md), including your product's CLI installation.
**Capability review:** 17 December 2026.

API tokens are usually bearer credentials: anyone who obtains one can use it until it expires or is revoked.

## Before saving a token

- Restrict scopes, repositories, projects, and environments. Prefer read-only access for reporting and AI-assisted analysis.
- Use separate tokens per person and purpose, with expiration dates and meaningful names.
- Record the owner, purpose, permissions, expiry, and revocation link in the vault item.
- Do not paste tokens into commands, source files, tickets, chat, shell profiles, or AI prompts.

A vault stores credentials; it does not restrict what the issuing service lets a token do.

## Bitwarden

1. Create a **Login** item per token, such as `jira-reporting` or `github-readonly`.
2. Put the token in its **Password** field. The username and website can describe the account and service. This convention lets us use `bw get password`.
3. Use the item's UUID in scripts to avoid ambiguous name searches.

### Sign in and unlock

```sh
bw login
```

Complete interactive sign-in. Do not copy a session secret into shell history. For an already logged-in but locked CLI:

```sh
BW_SESSION="$(bw unlock --raw)" && export BW_SESSION
bw sync
bw get item jira-reporting | jq -er '.id'
```

The final command prints only the matched item's UUID. Install `jq` if needed: `brew install jq` on macOS, or `sudo dnf install jq` on Fedora.

`BW_SESSION` is a **vault decryption secret**, not just an API token. Treat it as broad vault access. Do not store it in a file, shell profile, or command argument. Use a dedicated trusted terminal and do not launch untrusted applications from it.

### Retrieve without printing the token

```sh
jira_token="$(bw get password 11111111-1111-4111-8111-111111111111 --nointeraction)" || return
```

Replace the placeholder UUID. This example is for an interactive shell or function; in a standalone shell script, use `exit 1` rather than `return`. Never enable shell tracing (`set -x`) while handling secrets.

### End the CLI session

```sh
bw lock
unset BW_SESSION jira_token
```

CLI sessions are independent of desktop Touch ID and auto-lock. Do not assume locking the desktop app invalidates the CLI session. Its documented lifecycle requires `bw lock` or `bw logout`; opening another terminal does not revoke a copied session key.

## 1Password

1. Create an **API Credential** item per token, or use an appropriate item with a concealed field.
2. Save the token in its **credential** field.
3. Use the field's **Copy Secret Reference** action:

```text
op://Work/jira-reporting/credential
```

This is a locator, not the token. Copy the actual reference rather than guessing field labels; item types and custom sections can change the path.

Retrieve without printing the token:

```sh
jira_token="$(op read 'op://Work/jira-reporting/credential')" || return
```

Use this in an interactive shell or function; use `exit 1` instead of `return` in a standalone shell script. Unset `jira_token` afterward and never enable shell tracing.

Authentication follows the [desktop integration's session policy](vaults/1password.md#understand-authentication-frequency), not a mandatory prompt per call.

## Rotation and exposure

Create a replacement at the service, update the vault item, test its intended use, then revoke the old token. If it was exposed, revoke promptly and review activity rather than relying on moving it into a vault.

Locking a vault does not recall token values already delivered to applications. Only expiry or revocation at the issuing service stops a copied token.

Continue to [per-application delivery](using-tokens.md), [direct Python retrieval](python.md), or the [safe demo](../demo/README.md).

## Sources

### Bitwarden

- [Password Manager CLI and session lifecycle](https://bitwarden.com/help/cli/)

### 1Password

- [Secret references](https://www.1password.dev/cli/secret-references/)
- [CLI authorization security](https://www.1password.dev/cli/app-integration-security/)
