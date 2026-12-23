# TRUST-QA Release Checklist

## Repository

- [ ] Working directory clean.
- [ ] Release branch synchronized with main.
- [ ] Repository audit completed.
- [ ] Generated artifacts reviewed.
- [ ] Version configuration validated.

## Automated testing

- [ ] All unit tests passed.
- [ ] All integration tests passed.
- [ ] No missing baseline tests.
- [ ] Allure completeness verified.
- [ ] Coverage thresholds satisfied.
- [ ] Mutation testing passed.

## Database

- [ ] PostgreSQL integration verified.
- [ ] Flyway migrations verified.
- [ ] Transaction tests passed.
- [ ] Concurrency tests passed.

## Performance

- [ ] Smoke workload passed.
- [ ] Performance thresholds satisfied.
- [ ] Database consistency verified.

## Security

- [ ] Runtime security gate passed.
- [ ] Full security gate passed.
- [ ] Suppression validation passed.
- [ ] Docker transport patch verified.
- [ ] SBOM validated.

## Documentation

- [ ] README reviewed.
- [ ] CHANGELOG updated.
- [ ] Release notes reviewed.
- [ ] Upgrade instructions reviewed.

## Release candidate

- [ ] Candidate version validated.
- [ ] Application packaged.
- [ ] Artifact integrity verified.
- [ ] Release dashboard passed.
- [ ] Required GitHub Actions checks passed.

## Publication

- [ ] Protected pull request merged.
- [ ] Final Maven version verified.
- [ ] Release tag approved.
- [ ] Release artifact signed.
- [ ] Provenance verified.
- [ ] GitHub release published.
- [ ] Published artifacts independently verified.

## Post-release

- [ ] Next development version prepared.
- [ ] Release evidence archived.
- [ ] Temporary branches reviewed.
- [ ] Release retrospective completed.