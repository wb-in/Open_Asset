# Security Policy

**© 2026 Tamal Mitra — All Rights Reserved.**

## Protecting Secrets & Access
- Never commit Personal Access Tokens, API keys, passwords, or `.env` files to
  any repository.
- Store the scoped vault token **only** in GitHub Actions Secrets as
  `VAULT_TOKEN` (scoped strictly to `Contents: Read and write` on
  `wb-in/Open_Asset`).
- Rotate any token immediately if it is accidentally pasted in chat, logs, or
  screenshots.

## Reporting Unauthorized Exposure
If you believe any private asset, token, or proprietary document belonging to
**Tamal Mitra** has been exposed, contact **tamalmitra1@gmail.com** directly.
