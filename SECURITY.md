# Security Policy — Loomora AI

This is an **educational prototype**. No production security guarantees are made.

## Report vulnerabilities
Do not disclose API credentials, customer measurements, private orders or security findings in public GitHub issues. Contact the repository owner through an authenticated private channel.

## Secrets and privacy
Never commit `GROQ_API_KEY`, Google credentials, `.env` files or customer data. Use Colab Secrets or environment variables. All Day 1 facts and customer messages are synthetic. The `.gitignore` reduces accidental commits but does not retroactively remove exposed secrets.

## Safe model behavior
LLM replies are drafts and may be wrong. Any price, timeline or fabric availability claim requires verified business data. No stock mutations, payments, outbound emails, customer notifications or order confirmation should occur without authenticated owner approval and an audit log.

## Requirements before a real pilot
Access control, tenant isolation, encrypted storage/transit, rate limiting, input validation, data retention, incident response, audit trails, key rotation and independent security review.
