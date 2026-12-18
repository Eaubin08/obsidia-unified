# C865 — First Complete Physical G4Q Exchange

## Verdict

- `TCP_PC1_PC2`: **TESTED_FAIL** — TCP connection to `192.168.1.34:44695` failed (`TcpTestSucceeded=false`).
- `TLS_SERVER_AUTHENTICATION`: **BLOCKED** — no TLS session.
- `TLS_CLIENT_AUTHENTICATION`: **BLOCKED** — no TLS session or verified client certificate.
- `PC1_APPLICATION_AUTHENTICATION`: **BLOCKED** — not attempted.
- `PC2_APPLICATION_AUTHENTICATION`: **BLOCKED** — not attempted.
- `LIVE_CHALLENGE`: **BLOCKED** — no fresh challenge exchanged.
- `WITNESS_PUBLICATION`: **BLOCKED** — no publication requested.
- `WITNESS_RECEIPT_VERIFIED_ON_PC1`: **BLOCKED** — no receipt received.
- `PHYSICAL_MTLS`: **NOT_IMPLEMENTED / BLOCKED** — no authenticated physical exchange occurred.

## Evidence and limits

Local observations: hostname `DESKTOP-Q5MD7J7`; `ipconfig` showed `192.168.1.18` and two additional IPv4 interfaces; UTC clock was `2026-12-01T17:34:31Z`. `Test-NetConnection` to the requested endpoint returned `TcpTestSucceeded=false`. The workspace search found no C695 client or C850/C860 proof artifacts. The workspace is public; no private key was opened, printed, exported, or transferred. Certificate status, CA/CRL/snapshot hash matches, PC2 identity, server version (C860 vs C705), revocation, and all application-level claims remain **UNKNOWN / NOT VERIFIED**.

No remote action, certificate change, replay-store write, witness publication, sovereign write, or authorization was performed. Invariants: `KX108_AUTHORITY=UNCHANGED`, `SIGMA_POLICY=UNCHANGED`, `WRITER_INVOKED=FALSE`, `SOVEREIGN_ALLOW=FALSE`, `SOURCE_MUTATION=FALSE`, `FREEZE=HOLD`, `RELEASE=HOLD`.

## Required to resume

Restore network reachability to PC2 and provide the approved C695 client/proof bundle through a secure, non-public path accessible to PC1. Then rerun the complete protocol; this dossier does not certify any cryptographic or remote-server property.
