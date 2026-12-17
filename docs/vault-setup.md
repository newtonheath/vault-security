# Set up your vault

[Start here](../README.md) | Next: [Secure your SSH keys](ssh.md)

**Outcome:** an approved vault with MFA, recovery, and the desktop app and command-line helper you need.
**Platforms:** macOS and Fedora. Instructions work for personal and company-managed computers, subject to company policy.
**Capability review:** 17 December 2026.

## Before installing anything

- On a managed computer, use the approved installation method and credential-storage policy. Do not move company secrets into a personal account without approval.
- Separate work and personal credentials. Use individual SSH keys and API tokens rather than shared human credentials.
- Use a unique, strong account password and enable multifactor authentication. Save recovery instructions offline in an appropriate secure location.
- Enable disk encryption, automatic screen locking, and operating-system updates. A vault does not replace these controls.
- Before editing an existing shell or SSH configuration, make a dated backup and merge the examples. Do not replace the whole file.

## Choose your setup instructions

### Bitwarden

Follow [Bitwarden setup](vaults/bitwarden.md) for desktop installation, Touch ID or system authentication, and the `bw` CLI.

The desktop app supplies its SSH agent. The CLI is a separate session, and desktop biometric unlock does not unlock `bw`.

### 1Password

Follow [1Password setup](vaults/1password.md) for desktop installation, Touch ID or system authentication, and `op` CLI integration.

The desktop app supplies its SSH agent and can authorize CLI access. Use the native Linux package for these integrations.

## Shell conventions

Commands marked `sh` work in bash and zsh unless noted. Put persistent shell settings in `~/.zshrc` for zsh or `~/.bashrc` for interactive bash.

On macOS, bash login shells may need `~/.bash_profile` to source `~/.bashrc`. Do not duplicate settings unnecessarily. Never put plaintext tokens or vault sessions in these files.

## Verify before continuing

- You can sign in, lock, unlock, and recover the intended account.
- The desktop app's lock behavior is appropriate for your device.
- Your chosen CLI's version command works.
- You understand which account and vault hold work versus personal credentials.

Continue to [SSH keys](ssh.md) or [API tokens](api-tokens.md), depending on your task.
