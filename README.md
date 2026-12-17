# Vault security: SSH keys and API tokens

Practical guides for securing credentials on macOS and Fedora, on personal or company-managed computers.

Keep reusable secrets out of source code, shell profiles, and applications that do not need them. Prefer SSH agents over loose private-key files, and retrieve API tokens when needed instead of exporting them into every terminal.

## Start with your task

| Step | Guide | What you will do |
| --- | --- | --- |
| 1 | [Set up your vault](docs/vault-setup.md) | Configure accounts, recovery, and the right desktop/CLI tools |
| 2 | [Secure SSH keys](docs/ssh.md) | Choose algorithms and storage, set up an agent, and handle exceptions |
| 3 | [Create and store API tokens](docs/api-tokens.md) | Scope, save, retrieve, rotate, and revoke tokens |
| 4 | [Pass tokens to applications](docs/using-tokens.md) | Set up `~/.config/tokens`, shell functions, and per-app reference files |
| 5 | [Retrieve tokens in Python](docs/python.md) | Use direct vault lookup or an environment fallback with warnings |
| 6 | [Try the demo](demo/README.md) | Demonstrate the patterns using dummy values and presence-only scripts |

Choose the sections you need. Product instructions consistently list **Bitwarden first, then 1Password**. Skip the product and platform you do not use.

Installation details: [Bitwarden](docs/vaults/bitwarden.md) · [1Password](docs/vaults/1password.md).
Review and recovery: [security checklist](docs/security-checklist.md).

## Important boundaries

- A vault SSH agent can sign without giving the client its private key. An application using a normal API token usually must receive the token value.
- Environment cleanup reduces accidental exposure; it is **not a sandbox**. A compromised application or host may still access credentials.
- Hybrid post-quantum algorithms, hardware-backed keys, and Touch ID address different risks. See the SSH guide, including its separate check for incoming macOS Remote Login.
- Use company-approved accounts and installation methods. Do not put work credentials in personal vaults without approval.

## Run the demo or checks

From this repository's root, no vault is needed for the first dummy-token example:

```sh
DEMO_TOKEN=demo-only-not-a-real-secret python3 -B demo/scripts/report_env.py
```

Follow the [demo walkthrough](demo/README.md) for vault injection, multiple variables, direct retrieval, and optional manual copying to `~/.config/tokens`. Nothing installs itself or edits your shell profile.

Run the credential-free tests:

```sh
python3 -B -m unittest discover -s tests -v
```

**Capability review:** 17 December 2026. Sources are linked from the relevant guides. Recheck product support after upgrades. These are local-workstation patterns, not an unattended production secret-management design; validate interactive authentication and installation on both platforms before adopting them as policy.
