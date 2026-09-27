# Enphase House Access Next Steps

Date: 2026-06-21
Scope: obtain safe read-only access for AEAC V1; live writes remain blocked.

## Current Findings

- Enphase capability audit exists at `.workgraph/planforge/20260621-175434/enphase-capability-audit.md`.
- Known workspace env files did not contain Enphase/Enlighten/Envoy key names:
  - `/Users/braydon/projects/.env`
  - `/Users/braydon/.zshrc`
  - `/Users/braydon/.bashrc`
- No `experiments/skills/.env` or `house/.env` file was present during the safe scan.
- Filename-only search found no obvious existing Enphase credential file outside current AEAC artifacts.
- No secret values were printed or stored in this artifact.

## Access Path

1. Confirm Enphase account/app context:
   - Enphase developer account
   - API application/client
   - plan/access tier
   - owner authorization for the home system
   - target `system_id`

2. Configure credentials in a secret store or env file, not in code:
   - API key/header value
   - OAuth client id/secret if needed for refresh flow
   - refresh/access token material if already issued
   - target system id
   - optional gateway serial/local IP for read-only local experiments

3. Run read-only validation only:
   - confirm auth works
   - fetch system summary/latest telemetry/battery telemetry
   - record rate limits and stale-data behavior
   - do not call any PUT/POST/DELETE endpoints

4. Keep live writes blocked:
   - battery profile/reserve settings remain simulator/no-op until a separate human-approved capability file proves account plan, endpoint access, reversibility, idempotency, rollback, and read-before/write/read-after behavior.

## Open Questions For Braydon

- Which Enphase login/account owns the house system?
- Do you already have an Enphase Developer API app/API key, or only homeowner/app login access?
- Do you know the house `system_id`, IQ Gateway serial number, or local gateway IP?
- Where do you expect the existing token to live: Keychain, a `.env` file, a password manager export, browser download, or another repo?

## Recommended Next Workgraph Gate

Add or execute a credentials/access inventory task before implementation:

- Search only approved locations for Enphase credential labels.
- Never print token values.
- Produce a redacted credential manifest listing variable names, source path/keychain item label, and whether values are present.
- Then run a read-only auth smoke test after explicit human approval.

## User Update: Developer Account Not Linked To House

Braydon confirmed on 2026-06-21 that he has an Enphase developer account, but it is not tied to the house system.

Implication:

- Existing developer account/API app is not sufficient for house telemetry.
- Next step is owner/system authorization, not more implementation.
- AEAC must remain simulator/no-op until the house system is explicitly authorized and a read-only telemetry smoke test passes.

Required access step:

1. Use the Enphase developer OAuth/homeowner authorization flow to authorize the developer application against the homeowner account that owns the house system.
2. Confirm the authorized API token can list or access the target house `system_id`.
3. Store only secret references/variable names in repo artifacts; never commit token values.
4. Run read-only telemetry validation before any further AEAC dispatcher work.
