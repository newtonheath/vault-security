# Secure your SSH keys

[Start here](../README.md) | Previous: [Vault setup](vault-setup.md) | Next: [API tokens](api-tokens.md)

**Outcome:** choose an SSH algorithm and storage method, enroll the public key, and verify access.
**Prerequisites:** your [vault's desktop app](vault-setup.md), an SSH client, and permission to enroll a key at the destination.
**Capability review:** 17 December 2026. Recheck service support and organizational policy before a rollout.

## Choose an algorithm and storage separately

An SSH key pair contains a **public key**, which you register with GitHub, GitLab, or an administrator, and a **private key**, which you protect. Never upload a private key to a Git hosting service.

A **passphrase** encrypts a private-key file at rest; it is not a key algorithm. **Touch ID** authorizes access on your Mac. A **FIDO2 security key** is separate hardware that can keep the underlying private key non-exportable.

### From least protected to better protected storage

For a given supported algorithm, these generally provide progressively better protection against copying the private key:

| Storage and use | What remains on the computer | Main limitation |
| --- | --- | --- |
| Unencrypted private-key file | The usable private key | Anyone who reads it can copy and use it. Avoid. |
| Passphrase-encrypted private-key file | An encrypted key, decrypted during use | An attacker can copy it and guess the passphrase offline. |
| Password-manager SSH agent with approval | An encrypted vault cache; no loose private-key file needed | Still exportable software key material. Control agent access and vault unlock. |
| Hardware-backed SSH key with presence/verification | Usually a key-handle file; the underlying key stays in hardware | Hardware, client, server, and algorithm support must match. Plan recovery. |

**This is a storage ranking, not an overall cryptographic ranking.** A hardware-backed classical key is not post-quantum because it requires touch. A hybrid post-quantum software key may require a local encrypted file because your vault agent cannot use its algorithm.

### Recommended migration path

1. **Prefer hybrid ML-DSA-44/Ed25519 authentication where the client, server, and policy support it.** Today this may require a passphrase-protected local file.
2. **Where hybrid authentication is unavailable, use RSA-4096 as an interim option**, preferably through your vault agent. RSA is not post-quantum.
3. Treat existing Ed25519 and FIDO2 deployments as explicit compatibility/risk decisions, not automatically the strongest new-key choice. Follow your security team's migration guidance.

This follows recent [post-quantum migration advice](https://words.filippo.io/nsa-advisory/). Some product documentation still recommends Ed25519 by default. Product support and current cryptographic policy are different questions.

| Key type | Bitwarden SSH agent | 1Password SSH agent | Where it can be used |
| --- | --- | --- | --- |
| `mldsa44-ed25519` | Not in documented supported types | Not currently supported; vendor targets Q1 2027, not a guarantee | OpenSSH 10.6+ compatible clients and servers, subject to configuration |
| RSA-4096 using SHA-2 signatures | Supported | Supported | GitHub, GitLab, compatible internal servers |
| Ed25519 | Supported; currently the only type generated in-app | Supported | Widely deployed; review migration guidance before generating new keys |
| `ed25519-sk` / `ecdsa-sk` (FIDO2) | Not in documented supported types | Not in documented supported types | Compatible authenticator and OpenSSH builds; service policy applies |
| ECDSA P-384 | Not in documented supported types | Not supported | Compatible clients and servers; an alternative interim algorithm where allowed |

**Naming:** `ssh-keygen -t mldsa44-ed25519` uses a **hyphen**. The usual filename `id_mldsa44_ed25519` uses **underscores**. Its public-key algorithm identifier is `ssh-mldsa44-ed25519`.

### Check your destination

- **GitHub:** hybrid user-key support is being tracked, not generally available according to the [staff response](https://github.com/orgs/community/discussions/214623#discussioncomment-20144230). A server advertising an algorithm does not prove its key-upload UI accepts it.
- **GitLab:** [documents hybrid keys](https://docs.gitlab.com/user/ssh/#supported-ssh-key-types), requiring a compatible client and server implementation. Check your actual instance; FIPS mode and policy may restrict algorithms.
- **Internal servers:** ask administrators to confirm support. Do not weaken server policy or replace host keys as a side effect of changing your login key.
- **Incoming connections to a Mac:** Apple's **Remote Login** server is separate from a Homebrew client. Older Apple-supplied servers cannot accept the current hybrid format. [Check the destination's server](#incoming-ssh-to-a-mac) rather than assuming all macOS releases support it or all lack it.

An unsupported private key may be stored as a secure note or attachment, if your plan supports it, for **backup**. That does not make it usable by the vault's agent.

## Bitwarden: use the desktop SSH agent

1. Enable **Settings > App settings > Enable SSH agent**.
2. Configure **Ask for authorization when using SSH agent**. Start with frequent approval.
3. Create an **SSH key** item. Bitwarden currently generates Ed25519 in-app. For RSA-4096, generate an encrypted key using the [local-file instructions](#generate-a-passphrase-protected-key), then import it.
4. Use **Import key from clipboard** and enter the passphrase when asked. Imported keys must use supported OpenSSH or PKCS#8 formats. Clear the clipboard and clipboard-manager history afterward.
5. Enable Touch ID on macOS or supported system authentication on Fedora for vault unlock. This does not promise a biometric challenge for every signature.

Set the appropriate socket in your [shell startup file](vault-setup.md#shell-conventions). Choose **one**:

**macOS, downloaded desktop app:**

```sh
export SSH_AUTH_SOCK="$HOME/.bitwarden-ssh-agent.sock"
```

**macOS, Mac App Store app:**

```sh
export SSH_AUTH_SOCK="$HOME/Library/Containers/com.bitwarden.desktop/Data/.bitwarden-ssh-agent.sock"
```

**Fedora, native RPM:**

```sh
export SSH_AUTH_SOCK="$HOME/.bitwarden-ssh-agent.sock"
```

For GUI clients that do not inherit shell settings, configure their socket explicitly. OpenSSH can use `IdentityAgent` in a host-specific `~/.ssh/config` block. Review existing agent settings before changing them.

## 1Password: use the desktop SSH agent

1. Enable **Settings > Developer > Use the SSH agent**.
2. Create **New Item > SSH Key > Add Private Key > Generate New Key**, then select **RSA, 4096 bits** for the interim path.
3. Alternatively, import a supported RSA or Ed25519 key. A passphrase-protected import asks you to decrypt it once; 1Password then uses vault encryption.
4. Enable Touch ID on macOS or system authentication on Fedora, and review the separate SSH authorization settings.
5. Initially use your built-in **Personal**, **Private**, or **Employee** vault. Custom/shared vaults need [agent configuration](https://www.1password.dev/ssh/agent/config/).

Set the socket in your shell startup file:

**macOS:**

```sh
export SSH_AUTH_SOCK="$HOME/Library/Group Containers/2BUA8C4S2C.com.1password/t/agent.sock"
```

**Fedora:**

```sh
export SSH_AUTH_SOCK="$HOME/.1password/agent.sock"
```

For GUI clients or host-specific configuration, see the vendor's [`IdentityAgent` instructions](https://www.1password.dev/ssh/get-started/).

## Register and test the public key

Keep the desktop app running and open a new terminal:

```sh
ssh-add -l
```

This lists fingerprints, not private keys. Do not use `ssh-add path/to/private-key` to import into a vault agent; use the desktop import workflow.

Register the **public key** from the vault:

- **GitHub:** Settings > SSH and GPG keys > New SSH key, as an authentication key.
- **GitLab:** Edit profile > Access > SSH keys, with appropriate authentication usage.
- **Internal servers:** follow the approved enrollment process or give it to your administrator.

On first connection, compare the host fingerprint with the service's published fingerprints or an administrator's trusted record before accepting it.

```sh
ssh -T git@github.com
ssh -T git@gitlab.example.com
ssh your-user@server.example.com
```

Replace the example hosts and username. GitHub's success message says it does not provide shell access and can return status 1; read the message. Git remotes must use SSH URLs; HTTPS remotes use different authentication.

With many keys or accounts, save only the intended **public** key as `~/.ssh/work-git.pub` and merge a host-specific block:

```sshconfig
Host gitlab.example.com
  User git
  IdentityFile ~/.ssh/work-git.pub
  IdentitiesOnly yes
  ForwardAgent no
```

OpenSSH uses this public file to select the matching agent key. Put specific blocks before broad `Host *` defaults. Existing `IdentityAgent` settings may override `SSH_AUTH_SOCK`.

## When a local private-key file is necessary

Use this for unsupported hybrid keys, incompatible clients, or other approved restrictions. Do not export a vault key merely to avoid configuring its agent.

### Check client capabilities

```sh
ssh -V
ssh -Q key | grep -x 'ssh-mldsa44-ed25519'
```

The second command must print the algorithm for the hybrid example. Client support does not prove server support. Use a current patched release, not just the minimum version. Experimental keys from before 10.6 used a different identifier and must be regenerated per the release notes.

**macOS:** if the supplied client is too old and policy allows Homebrew:

```sh
brew install openssh
export PATH="$(brew --prefix openssh)/bin:$PATH"
```

Check `command -v ssh ssh-keygen ssh-add ssh-agent`. Do not replace Apple's binaries. A newer client may lack Apple's Keychain flags. This changes tools for **outgoing** connections, not the **incoming** Remote Login server.

**Fedora:**

```sh
sudo dnf upgrade openssh openssh-clients
```

Your release's repositories may not yet provide the required version. Do not install an unreviewed SSH build or disable system crypto policy to force support.

### Incoming SSH to a Mac

macOS supports incoming SSH through [Remote Login](https://support.apple.com/guide/mac-help/allow-a-remote-computer-to-access-your-mac-mchlp1066/mac). The limitation on older releases is **hybrid authentication**, not SSH access in general.

| Direction | Relevant software | What a Homebrew client upgrade changes |
| --- | --- | --- |
| Your Mac connects to another host | The `ssh` client invoked | Can add hybrid-key support for outgoing connections |
| Another host connects to your Mac | Remote Login's `sshd` server | Nothing about the built-in server's version or accepted algorithms |

On the **destination Mac**, check Apple's binaries explicitly:

```sh
/usr/bin/ssh -V
/usr/sbin/sshd -V
```

The first is the client; the second is the server. Both ends need current hybrid support compatible with OpenSSH 10.6+. The 10.4/10.5 experimental formats are not interchangeable.

On a server supporting `-G`, check default accepted user-key algorithms without starting a server or reading deployed configuration:

```sh
/usr/sbin/sshd -G -f /dev/null |
  grep -i '^PubkeyAcceptedAlgorithms ' |
  tr ' ,' '\n' |
  grep -x 'ssh-mldsa44-ed25519'
```

If the diagnostic is unsupported or the algorithm is absent, do not rely on hybrid authentication. Even if present, an administrator must check deployed configuration and a real connection. Defaults do not prove Remote Login is enabled, your key is enrolled, or policy permits it.

**Until the destination supports and accepts the hybrid key, use RSA-4096 for that Mac.** Do not replace Apple's server, modify its launch service, or enable Remote Login merely to complete this guide. A separate managed server needs its own approved setup, patching, and recovery plan.

A Mac may support hybrid key exchange while lacking current hybrid user-key authentication. These are separate capabilities.

### Generate a passphrase-protected key

Create the directory if needed:

```sh
mkdir -p "$HOME/.ssh"
chmod 700 "$HOME/.ssh"
```

Check the chosen filename and `.pub` partner do not exist. **Stop if prompted to overwrite anything.** Run only the command you need.

**Preferred hybrid, with compatible OpenSSH 10.6+ systems:**

```sh
ssh-keygen -t mldsa44-ed25519 -a 100 \
  -f "$HOME/.ssh/id_mldsa44_ed25519_work" -C "work-hybrid"
```

**RSA-4096 interim option, also suitable for vault import:**

```sh
ssh-keygen -t rsa -b 4096 -a 100 \
  -f "$HOME/.ssh/id_rsa_work" -C "work-rsa"
```

Enter a long, unique passphrase interactively, not in command arguments. `-a 100` increases the cost of guessing a stolen file's passphrase; it does not change the authentication algorithm.

Restrict the private file, substituting the RSA filename if applicable:

```sh
chmod 600 "$HOME/.ssh/id_mldsa44_ed25519_work"
```

Store the passphrase in your vault. If you back up the encrypted private file there too, access to both unlocks the key.

Register the `.pub` file as above. For an internal hybrid key, merge:

```sshconfig
Host server.example.com
  User your-user
  IdentityFile ~/.ssh/id_mldsa44_ed25519_work
  IdentitiesOnly yes
  IdentityAgent none
  ForwardAgent no
```

`IdentityAgent none` bypasses an incompatible agent. OpenSSH reads the encrypted file and asks for its passphrase. This is an explicit per-host choice, not a downgrade when vault approval is denied.

For optional short-lived caching, use a compatible native agent in a dedicated shell:

```sh
ssh-agent "$SHELL"
ssh-add -t 1h "$HOME/.ssh/id_mldsa44_ed25519_work"
```

In that shell, override `IdentityAgent none` for the connection:

```sh
ssh -o 'IdentityAgent SSH_AUTH_SOCK' your-user@server.example.com
```

The agent holds the decrypted key in memory for its configured lifetime. Exit the shell when finished. Do not globally replace vault-agent settings or enable agent forwarding for convenience.

## Where FIDO2 hardware fits

Hardware-backed keys prevent private-key extraction and can require physical presence, but do not currently supply this guide's ML-DSA hybrid algorithm. They are not the post-quantum replacement.

On an approved compatible OpenSSH build and authenticator:

```sh
ssh-keygen -t ed25519-sk -O verify-required \
  -f "$HOME/.ssh/id_ed25519_sk_work" -C "work-hardware"
```

The authenticator may require a PIN and touch. `verify-required` support varies. `ecdsa-sk` is an alternative on some hardware, but adding `-b 384` does not make its fixed curve ECDSA P-384. Confirm current policy before enrolling either.

The local file is a handle, not a substitute for the authenticator. Register a second independently generated authenticator key or another recovery method. A website passkey saved in a vault is not automatically an OpenSSH FIDO2 key; neither vault agent above is a general FIDO authenticator.

## Verify, migrate, and recover

- `ssh-add -l` should show the intended agent's fingerprints.
- `ssh -G server.example.com` inspects effective client configuration without connecting. Check `identityfile`, `identityagent`, and `forwardagent`.
- Verify real access with the intended key and expected approval. Review `ssh -v` locally if needed; redact infrastructure metadata before sharing.
- Keep a recovery connection open while testing. Retire obsolete authorized keys and unnecessary local copies only after verifying their replacements.
- Importing a key does not remove old copies, backups, or past exposure. SSD deletion is not a reliable secure-erasure promise. A fresh vault key and retirement of the old credential is often cleaner.

Your user key authenticates you; the server's host key authenticates the server. A separate key-exchange algorithm protects confidentiality. Changing your user key alone does not make the whole connection post-quantum. Ask administrators to verify hybrid exchange, such as `mlkem768x25519-sha256`, and host-authentication migration too.

Do not silence weak-crypto warnings or enable SHA-1 `ssh-rsa` signatures merely to connect. An RSA public-key line may begin `ssh-rsa` while safely using RSA-SHA2 signatures.

## Sources

### Bitwarden

- [Types, generation, import, and limitations](https://bitwarden.com/help/about-ssh/)
- [Agent setup and socket paths](https://bitwarden.com/help/ssh-agent/)

### 1Password

- [SSH setup](https://www.1password.dev/ssh/get-started/) and [supported types](https://www.1password.dev/ssh/manage-keys/)
- [Hybrid support status and target](https://1password.com/blog/what-nsas-post-quantum-guidance-means-for-1password-customers)

### SSH and destinations

- [OpenSSH 10.6 release notes](https://www.openssh.com/txt/release-10.6) and [`ssh-keygen` manual](https://man.openbsd.org/ssh-keygen)
- [Filippo Valsorda's migration advice](https://words.filippo.io/nsa-advisory/), an interpretation of the linked government advisory, not a claim that every classical algorithm has a publicly demonstrated break
- [GitHub staff response on hybrid support](https://github.com/orgs/community/discussions/214623#discussioncomment-20144230)
- [GitHub key generation and hardware keys](https://docs.github.com/en/authentication/connecting-to-github-with-ssh/generating-a-new-ssh-key-and-adding-it-to-the-ssh-agent)
- [GitLab algorithms and requirements](https://docs.gitlab.com/user/ssh/)
- [Apple Remote Login](https://support.apple.com/guide/mac-help/allow-a-remote-computer-to-access-your-mac-mchlp1066/mac)
