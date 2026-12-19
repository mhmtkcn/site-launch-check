# Website launch review

Record environment, release ID, UTC capture time, route category and evidence owner. Keep sensitive artifacts outside the repository.

## First hour

| Control | Evidence to review | Expected outcome |
| --- | --- | --- |
| Domain and TLS | Registrar and CDN records, certificate monitor | MFA, accountable renewal owner, valid chain and hostnames, HTTPS redirects and expiry alerts |
| Production boundary | Deployment manifest and access policy | Debug off, separate staging credentials, private origin and storage where appropriate |
| Secrets | Build and secret scanning summaries | No active credentials in public assets or logs. Revoke confirmed leaks immediately and review access history |
| Identity | Privileged account inventory and session tests | MFA for admins, revocation on logout and recovery, appropriate cookie scope and lifetime |
| Authorization | Existing role and tenant isolation test results | Server enforces ownership and permissions on every read, change and export |
| Caching | CDN rules and sanitized response samples | Personalized content stays out of shared caches, including error responses |
| Browser policy | Final HTML response and CSP reports | Intended scripts and embedding only. Review third-party tag changes and consent |
| Recovery | Rollback record, restore exercise and paging receipt | Named responder can revert the release and recover data within agreed objectives |

Confirmed cross-customer disclosure, exposed active credentials or unauthorized privileged access warrant immediate containment and incident response. Preserve evidence privately. Missing evidence needs an owner and deadline. A header recommendation alone does not establish compromise.

## First day and after relevant changes

- **Applications** — Review existing tests for server-side validation, parameterized database access, contextual output encoding and request forgery protection. Verify error responses omit internals.
- **APIs and integrations** — Confirm explicit browser origin policy, service identity, least privilege, webhook authentication, duplicate-delivery handling and spending limits.
- **Uploads and imports** — Review size limits, quarantine, storage permissions, content handling and outbound network restrictions.
- **Account recovery** — Check expiry, single use, session invalidation and notification evidence. Include support-assisted recovery.
- **Supply chain** — Match deployed artifacts to reviewed commits and lockfiles. Triage existing dependency advisories, build permissions and third-party scripts.
- **Operations** — Confirm abuse limits, redaction, log retention, alert delivery and incident contacts. Check that old DNS targets and abandoned integrations have owners.
- **Privacy** — Review analytics payloads, retention, export access and deletion records. Exclude personal data from shared reports.

## Ongoing

Compare the same route classes after each deployment. Review alerts continuously, outstanding advisories weekly and restore tests periodically. Revisit the threat model after identity, payment or tenant-boundary changes. For sensitive applications, arrange independent assessment against a scoped OWASP ASVS baseline.

Record each action as **evidence → impact → owner → due date → retest result**.
