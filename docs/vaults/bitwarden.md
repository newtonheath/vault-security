# Bitwarden setup

[Vault setup](../vault-setup.md) | Next: [SSH keys](../ssh.md) or [API tokens](../api-tokens.md)

**Outcome:** Bitwarden desktop and `bw` installed, with the account and unlock methods configured.
**Before starting:** read the shared [account, device, and recovery safeguards](../vault-setup.md).
**Capability review:** 17 December 2026.

Install **Bitwarden Password Manager**, not the separate Secrets Manager product. The desktop app supplies the SSH agent; the `bw` Password Manager CLI retrieves API tokens. Unlocking the desktop app does **not** unlock the CLI.

## macOS

1. Install the desktop app from the [official downloads page](https://bitwarden.com/download/) or Mac App Store.
2. Open it, sign in, and enable **Settings > Security > Unlock with Touch ID** on compatible Macs.
3. For API-token examples, install Node.js and Python using [Homebrew](https://brew.sh/), if your organization permits it:

```sh
brew install node python
npm install --global --prefix "$HOME/.local" @bitwarden/cli
```

## Fedora

1. From the [official downloads page](https://bitwarden.com/download/), choose the desktop **RPM** for your supported architecture. Save or rename it to `~/Downloads/Bitwarden.rpm`.
2. Install the local package and helpers:

```sh
sudo dnf install "$HOME/Downloads/Bitwarden.rpm"
sudo dnf install nodejs npm python3 openssh-clients libsecret
npm install --global --prefix "$HOME/.local" @bitwarden/cli
```

Open the app and sign in. Enable **Unlock with system authentication** if supported by your desktop and configured authentication methods. A normal Fedora GNOME session supplies a Polkit authentication agent; minimal desktops may need one configured.

The RPM does not provide Bitwarden's built-in automatic updates. Keep it updated through your approved process. Flatpak is another supported option, but has a different SSH socket path and extra biometric setup.

## Both platforms: make the CLI available

Add this line to your shell startup file, then open a new terminal:

```sh
export PATH="$HOME/.local/bin:$PATH"
```

Verify without retrieving a secret:

```sh
bw --version
python3 --version
```

If you use Bitwarden's EU cloud, configure it **before** logging in:

```sh
bw config server https://vault.bitwarden.eu
```

CLI login, unlock, session handling, and token retrieval are in [API tokens](../api-tokens.md). Keep CLI sessions short: desktop auto-lock is not a substitute for `bw lock`.

## Sources

- [Downloads](https://bitwarden.com/download/)
- [Desktop package capabilities](https://bitwarden.com/help/desktop-app-feature-support/)
- [Biometric setup](https://bitwarden.com/help/biometrics/)
- [Password Manager CLI](https://bitwarden.com/help/cli/)
