# TRUST-QA Release Verification

## Purpose

This document describes how consumers can verify
TRUST-QA release artifacts before executing the application.

## Required tools

- Git
- GitHub CLI with attestation verification support
- Cosign
- Python 3.11 or later
- Bash

## Official repository

https://github.com/ragouguelaba-ak/TRUST-QA

## Expected release artifacts

| Artifact | Purpose |
|---|---|
| trust-qa-VERSION.jar | Executable application |
| trust-qa-sbom.json | CycloneDX JSON SBOM |
| trust-qa-sbom.xml | CycloneDX XML SBOM |
| release-metadata.json | Release metadata |
| SHA256SUMS | SHA-256 checksum manifest |
| SHA256SUMS.sigstore.json | Sigstore signature bundle |

## Download

Use a trusted checkout of the verification scripts.

After the release has been published, run:

```bash
./scripts/download-release.sh v0.3.0
```

The default destination is:

```text
$HOME/TRUST-QA-downloads/v0.3.0
```

## Establish the expected source commit

Obtain the approved release commit from a trusted
release record or independently reviewed source reference.

Do not rely exclusively on the downloaded metadata
to establish the expected commit.

## Verify release artifacts

Replace the placeholder with the approved 40-character
source commit.

```bash
TAG="v0.3.0"

EXPECTED_COMMIT="<approved-source-commit>"

DIRECTORY="$HOME/TRUST-QA-downloads/$TAG"

./scripts/verify-downloaded-release.sh \
  "$TAG" \
  "$EXPECTED_COMMIT" \
  "$DIRECTORY"
```

## Expected signing identity

```text
https://github.com/ragouguelaba-ak/TRUST-QA/.github/workflows/release.yml@refs/tags/v0.3.0
```

## Expected OIDC issuer

```text
https://token.actions.githubusercontent.com
```

## Verification requirements

The verification process checks:

1. Release version and tag.
2. Expected artifact inventory.
3. File integrity.
4. SHA-256 checksum manifest.
5. Sigstore signature.
6. Certificate identity.
7. OIDC issuer.
8. Release metadata.
9. Expected source commit.
10. GitHub artifact provenance.

## Failure handling

Do not execute the application if verification fails.

Preserve the downloaded evidence and record:

- Release tag
- Expected commit
- Verification command
- Error message
- Download date
- GitHub release URL

Report suspected release integrity problems through
the repository's security reporting process.

## Verification limitations

Successful verification establishes the checked artifact
integrity and provenance properties.

It does not guarantee that the software is free of
vulnerabilities or implementation defects.

## Automated regression tests

```bash
python3 scripts/test-provenance.py

python3 scripts/test-consumer-verification.py
```

The regression tests use controlled local fixtures.
Production verification requires published artifacts,
valid signatures and GitHub attestations.
