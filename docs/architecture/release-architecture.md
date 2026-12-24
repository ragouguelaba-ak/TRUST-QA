# TRUST-QA Secure Release Architecture

## 1. Purpose

The release architecture provides automated quality
verification, artifact integrity checks and independently
verifiable software distribution.

## 2. Release lifecycle

```mermaid
flowchart TD
    A[Development Branch] --> B[Pull Request]

    B --> C[Regression Tests]
    B --> D[Dependency Security]
    B --> E[SBOM Verification]

    C --> F[Protected Main Branch]
    D --> F
    E --> F

    F --> G[Publication Preflight]
    G --> H[Authorized Version Tag]

    H --> I[Release Verification]
    I --> J[Artifact Preparation]
    J --> K[Sigstore Signing]

    K --> L[GitHub Attestations]
    L --> M[Provenance Verification]

    M --> N[GitHub Release]
    N --> O[Consumer Verification]
    O --> P[Post-Release Audit]
```

## 3. Repository governance

The release process includes:

- Protected main branch.
- Required automated checks.
- Release tag creation restrictions.
- Release tag update restrictions.
- Release tag deletion restrictions.
- Production environment deployment restrictions.
- Explicit publication authorization.

## 4. Workflow architecture

| Workflow | Function |
|---|---|
| [tests.yml](../../.github/workflows/tests.yml) | Build and automated tests |
| [security.yml](../../.github/workflows/security.yml) | Dependency security analysis |
| [sbom.yml](../../.github/workflows/sbom.yml) | Software inventory |
| [concurrency.yml](../../.github/workflows/concurrency.yml) | Concurrency verification |
| [signing-rehearsal.yml](../../.github/workflows/signing-rehearsal.yml) | Signing infrastructure rehearsal |
| [release.yml](../../.github/workflows/release.yml) | Release verification and publication |

## 5. Quality gate architecture

| Gate | Release requirement |
|---|---|
| Application tests | At least 218 |
| Line coverage | At least 95% |
| Branch coverage | At least 85% |
| Mutation kill rate | At least 90% |
| Blocking dependency findings | Zero |
| Artifact verification | Successful |
| Release tooling tests | Successful |
| Performance smoke test | Successful |

## 6. Software inventory

The release process produces CycloneDX software bills
of materials in JSON and XML formats.

The inventory provides dependency information for
software supply-chain review.

## 7. Keyless signing

```mermaid
sequenceDiagram
    participant G as GitHub Actions
    participant O as GitHub OIDC
    participant C as Cosign
    participant S as Sigstore

    G->>C: Sign SHA256SUMS
    C->>O: Request identity token
    O-->>C: Workflow identity
    C->>S: Request signing certificate
    S-->>C: Short-lived certificate
    C-->>G: Signature bundle
    G->>C: Verify signature and identity
    C-->>G: Verification result
```

The signing workflow uses a GitHub Actions workflow
identity and a short-lived signing certificate.

The release signature covers the checksum manifest.

## 8. Artifact provenance

The release workflow generates and verifies attestations
for five artifacts.

| Artifact | Provenance verification |
|---|---|
| Application JAR | Required |
| JSON SBOM | Required |
| XML SBOM | Required |
| Release metadata | Required |
| SHA256SUMS | Required |

Verification restricts the expected repository,
workflow identity, source commit and source reference.

## 9. Consumer verification

```mermaid
flowchart TD
    A[Downloaded Release] --> B[Inventory Validation]
    B --> C[Checksum Validation]
    C --> D[Signature Verification]
    D --> E[Certificate Identity Verification]
    E --> F[Metadata Verification]
    F --> G[Provenance Verification]
    G --> H{All checks successful?}

    H -->|Yes| I[Accept Release]
    H -->|No| J[Reject Release]
```

Implementation:

- [Download release](../../scripts/download-release.sh)
- [Verify downloaded release](../../scripts/verify-downloaded-release.sh)
- [Verify signatures](../../scripts/verify-signatures.sh)
- [Verify provenance](../../scripts/verify-provenance.sh)
- [Verify artifact integrity](../../scripts/verify-release.py)

## 10. Negative verification tests

The release tooling includes checks for:

- Modified artifact contents.
- Missing release assets.
- Incorrect release metadata.
- Invalid version formats.
- Incorrect source commits.
- Invalid checksum manifests.
- Failed provenance verification.
- Incorrect signing identities.

## 11. Recorded production release

| Property | Value |
|---|---|
| Version | 0.3.0 |
| Tag | v0.3.0 |
| Publication date | December 24, 2026 |
| Published assets | 6 |
| Verified artifact attestations | 5 |
| Publication preflight | 39/39 |
| Post-release audit | 33/33 |

Approved release commit:

```text
6934d471582b22147be3c58469cc0e143469e8a4
```

- [Official release](https://github.com/ragouguelaba-ak/TRUST-QA/releases/tag/v0.3.0)
- [Production workflow](https://github.com/ragouguelaba-ak/TRUST-QA/actions/runs/51514801936)

## 12. Security boundaries

Signature and provenance verification establish specific
integrity and origin properties.

They do not establish the absence of vulnerabilities,
business logic defects or compromised build dependencies.

Additional assurance depends on source review, dependency
analysis, test effectiveness and repository governance.

## 13. Further reading

- [Release policy](../release/RELEASE_POLICY.md)
- [Release verification](../releases/verification.md)
- [Release checklist](../releases/release-checklist.md)
- [Vulnerability register](../security/vulnerability-register.md)
