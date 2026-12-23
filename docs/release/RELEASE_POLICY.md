# TRUST-QA Release Policy

## Purpose

This policy defines the conditions for generating,
verifying, signing and publishing TRUST-QA releases.

## Version management

Development versions use Maven snapshot identifiers.

Stable releases use MAJOR.MINOR.PATCH versions.

Git release tags follow the vMAJOR.MINOR.PATCH format.

The Git tag must match the Maven project version.

## Quality requirements

| Metric | Requirement |
|---|---:|
| Automated application tests | At least 218 |
| Test failures | 0 |
| Test errors | 0 |
| Unexpected skipped tests | 0 |
| Line coverage | At least 95% |
| Branch coverage | At least 85% |
| Mutation kill rate | At least 90% |
| Allure reporting completeness | 100% |
| Runtime blocking findings | 0 |
| Full dependency blocking findings | 0 |
| Release tooling tests | 12 passing |
| SBOM validation | Required |
| Performance smoke test | Required |

## Release artifacts

Every release includes:

- Executable Spring Boot JAR.
- CycloneDX JSON inventory.
- CycloneDX XML inventory.
- Release metadata.
- SHA-256 checksum manifest.
- Sigstore signature bundle.

## Release integrity

Release artifacts are prepared before publication.

The signing job consumes the artifacts produced by
the successful verification job.

Artifact contents are checked against the checksum
manifest before signing.

The checksum manifest is signed using Sigstore.

GitHub provenance attestations are generated for
the release artifacts.

## Publication conditions

Publication requires:

- Successful release verification.
- A stable Maven version.
- A matching protected Git tag.
- A commit reachable from the main branch.
- An enabled release publication variable.
- Production environment authorization.
- Successful signature verification.
- Successful provenance verification.

## Security exceptions

Every vulnerability suppression requires a documented
component-specific justification and expiration date.

Unresolved blocking findings prevent publication.

## Dry-run policy

Dry runs may use snapshot versions.

Dry runs can prepare and validate unsigned candidates.

Dry runs cannot publish or sign production releases.

## Release failure

A failed release check requires investigation.

A failed publication must be reviewed before retrying.

Previous published releases must remain available
unless a documented incident requires their removal.