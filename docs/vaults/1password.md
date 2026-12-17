# 1Password setup

[Vault setup](../vault-setup.md) | Next: [SSH keys](../ssh.md) or [API tokens](../api-tokens.md)

**Outcome:** the desktop app and `op` CLI installed, with desktop authentication integrated.
**Before starting:** read the shared [account, device, and recovery safeguards](../vault-setup.md).
**Capability review:** 17 December 2026.

The desktop app provides SSH-agent support and optional biometric CLI integration.

## macOS

Install from the [official downloads page](https://1password.com/downloads/mac/), or use [Homebrew](https://brew.sh/):

```sh
brew install --cask 1password
brew install 1password-cli python
```

Open the app, sign in, and enable **Settings > Security > Touch ID** on compatible Macs.

## Fedora

Use the native RPM installation, **not Flatpak or Snap**, for SSH-agent and desktop CLI integration.

For x86-64 Fedora, download the desktop [RPM from 1Password](https://support.1password.com/install-linux/#fedora-or-red-hat-enterprise-linux). Save or rename it to `~/Downloads/1password.rpm`, then:

```sh
sudo dnf install "$HOME/Downloads/1password.rpm"
sudo dnf install 1password-cli python3 openssh-clients
```

The desktop RPM configures 1Password's signing key and update repository, which also supplies `1password-cli`. Review that repository addition according to company policy.

For ARM or other unsupported RPM configurations, follow the vendor's architecture-specific instructions rather than installing an x86-64 package.

Open the app, sign in, and enable **Settings > Security > Unlock using system authentication**. Desktop CLI integration requires Polkit and a running Polkit authentication agent.

## Both platforms: enable CLI integration

Enable **Settings > Developer > Integrate with 1Password CLI**, then:

```sh
op --version
op vault list
python3 --version
```

The second command lists vault metadata and may prompt for authentication.

With work and personal accounts, select the correct account with `op signin`, or set the non-secret `OP_ACCOUNT` to its sign-in address. Copy secret references from the intended vault.

These instructions assume interactive desktop authentication. Do not leave `OP_SERVICE_ACCOUNT_TOKEN`, `OP_CONNECT_TOKEN`, or `OP_CONNECT_HOST` set from a different automation workflow and assume you are testing the biometric path.

## Understand authentication frequency

Direct `op read`, including from Python, does not guarantee a prompt on every run. The documented desktop integration authorizes a terminal session for **10 minutes of inactivity**, refreshed by use, with a **12-hour maximum**. New terminal sessions require authorization; locking 1Password revokes existing authorization.

Vault auto-lock and SSH-agent approval settings are separate controls. Do not promise “set CLI authentication to every few hours” based on an SSH-agent setting. Less frequent approval trades convenience for a longer access window.

## Sources

- [Linux installation and integration restrictions](https://support.1password.com/install-linux/)
- [CLI installation and integration](https://www.1password.dev/cli/get-started/)
- [CLI authorization security and timeouts](https://www.1password.dev/cli/app-integration-security/)
