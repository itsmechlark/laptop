# Cryptographic configuration

Read this when the map lists TLS versions, key-exchange groups, cipher suites,
signature algorithms, key sizes, certificates, pins, or trust anchors. Misused
primitives — a fast password hash, a fixed IV, a weak random source — are the
*Secrets and crypto* row in `SKILL.md`, not this file.

## Hunt

- **A TLS maximum capped at 1.2** where both ends could negotiate 1.3, which
  shuts out post-quantum key exchange. 1.2 remains the accepted fallback for a
  peer that genuinely lacks 1.3.
- **An explicit group list that omits the hybrid post-quantum groups** (RFC
  10024, such as X25519MLKEM768). An explicit list replaces the library default,
  so it drops them even where the library would offer them.
- **A weak group added to a preference list:** a curve weaker than P-256 or
  X25519 (such as P-192 or P-224), or a finite-field DH group under 3072 bits.
- **TLS 1.3 cipher suites set as though they chose key exchange.** 1.3
  configures groups separately, so key exchange falls to a default nobody
  checked.
- **An application-level retry that drops the post-quantum groups** after a
  failed handshake, letting an on-path attacker force the downgrade.
- **A new long-lived key, certificate, or code- or firmware-signing key** on an
  algorithm or size the project's crypto policy is retiring.
- **A trust anchor or certificate pin compiled in** with no way to rotate it.

An `openssl s_client` handshake against a local server shows which group it
actually negotiates.

## Rate it

A weakened key exchange needs no active attacker: anyone on the path who records
the traffic now can decrypt it once the algorithm falls, so a passive recorder
is the trigger. Rate it High only when the data it protects must stay secret for
years — credentials, health or financial records — and Medium otherwise; never
Critical, because the exposure is deferred rather than realized.

Code that merely hasn't adopted post-quantum crypto yet is not a finding. A
change that removes or blocks it is.
