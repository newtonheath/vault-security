# Verify your setup and plan recovery

[Start here](../README.md)

Use this checklist to review your own setup or a shared rollout.

## Verify without exposing secrets

- `ssh-add -l` shows the intended agent's fingerprints.
- `ssh -G server.example.com` shows effective SSH client configuration without connecting. Check `identityfile`, `identityagent`, and `forwardagent`.
- Verify a real SSH connection uses the intended key and expected approval. Redact infrastructure metadata before sharing diagnostics.
- Run the [demo's presence-only report](../demo/scripts/report_env.py) through your token launcher. Do not dump `env`, `printenv`, or token values.
- In a fresh terminal without exported tokens, verify the report shows missing.
- Test denied vault authorization and a missing item. The launcher or direct lookup must stop, not silently use an inherited credential.
- Test Python with no provider configured and a dummy environment value. Confirm the warning.
- Check logs, shell profiles, application credential stores, and backups for old plaintext secrets. Rotate any exposed token.

## Checklist

- [ ] Approved vault, account ownership, MFA, and recovery are documented.
- [ ] Work and personal credentials are separated.
- [ ] SSH algorithms and storage are selected separately; hybrid support is tracked per destination.
- [ ] Incoming macOS SSH support is checked on the server, not inferred from a Homebrew client.
- [ ] Local private-key exceptions have passphrases, restricted permissions, and an owner.
- [ ] API tokens have minimal scopes, an owner, an expiry, and a revocation procedure.
- [ ] Each application receives only its necessary tokens, especially AI tools.
- [ ] Everyone understands that vault lock does not recall delivered tokens.
- [ ] Lost-device and offboarding procedures revoke tokens and authorized SSH keys.
- [ ] A second access/recovery method is tested before old credentials are retired.
- [ ] Product support and these guides are reviewed after upgrades and policy changes.

## If a token or key is exposed

Revoke the token or remove its authorized public key at the destination, issue a replacement, review activity, and update references if needed.

Deleting a file or moving a secret into a vault does not invalidate stolen copies. Vault locking is not revocation. See [token rotation](api-tokens.md#rotation-and-exposure) and [SSH migration safety](ssh.md#verify-migrate-and-recover).
