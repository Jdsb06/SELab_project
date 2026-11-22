# Security policy

This project is a local coursework demonstration using simulated value. Report
suspected security defects privately to a repository maintainer or through the
repository's private vulnerability reporting if enabled. Include the affected
commit, impact, safe reproduction, and expected behavior. Redact credentials,
personal data, and real financial records.

Maintain credentials in environment configuration, with examples limited to
variable names and safe defaults. Use secret scanning before committing and in
CI. Apply least-privilege workflow permissions. Coordinate credential revocation
and replacement if a credential is exposed.

The security maintainer records an issue with sanitized reproduction details
after triage. Significant defects need a regression test, reviewer approval
and traceability to the affected requirement before closing the issue.

CodeQL advanced setup runs on eligible public repositories. On an eligible
private repository, enable GitHub Code Security and set the Actions repository
variable `ENABLE_CODEQL=true`. Gitleaks and dependency auditing run in CI
independently.
