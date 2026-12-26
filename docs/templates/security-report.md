---
artifact: security-report
feature_id: FEAT-001
stage: security
version: 1
status: draft
author_role: security-maker
commit_sha: <commit sha>
inputs:
  - path: docs/constitution.md
    version: 1
  - path: architecture/architecture.md
    version: 1
  - path: development/dev-report.md
    version: 1
  - path: qa/qa-spec.md
    version: 1
  - path: decisions.md
    version: 1
created: 2026-01-01T00:00:00Z
updated: 2026-01-01T00:00:00Z
---

# Security Assessment Report — <Feature Title>

## 1. Scope & Assets
<Feature, build/commit, assets, data classifications, trust boundaries.>

## 2. Threat Model
| Threat ID | Threat / abuse case | Boundary / surface | Mitigation / control | Block/Contract | Status |
| :--- | :--- | :--- | :--- | :--- | :--- |
| THR-001 | | | | | |

## 3. Authentication & Authorization Verification
| Check | Evidence (code/test) | Result |
| :--- | :--- | :--- |
| Server-side authorization | | |
| IDOR / privilege escalation | | |

## 4. Input Validation & Injection Checks
| Surface | Class checked (SQLi/XSS/command/template) | Evidence | Result |
| :--- | :--- | :--- | :--- |

## 5. Scans
| Scan | Command / tool | Version / commit | Output path | Result |
| :--- | :--- | :--- | :--- | :--- |
| Secret scan | | | | |
| SCA / dependency scan | | | | |
| SAST | | | | |

## 6. Sensitive Data & Hardening
- Encryption in transit / at rest: <...>
- PII redaction / logging / retention: <...>
- Security headers, CORS, CSRF, rate limiting, session/token handling: <...>

## 7. Findings Register
| Vuln ID | Severity / CVSS | Title | Reproduction | Remediation | Owner | Status |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| VUL-001 | | | | | | |

## 8. Accepted Risks / Exceptions
| Finding | Rationale | Compensating control | Approver |
| :--- | :--- | :--- | :--- |

## 9. Sign-off
- Verdict: `pass | fail`
- Unresolved critical/high findings: <...>
- Residual risk: <...>

## 10. Open Questions & Assumptions
| ID | Question/Assumption | Owner | Status |
| :--- | :--- | :--- | :--- |

## 11. Change Log
| Version | Date | Author | Change |
| :--- | :--- | :--- | :--- |
| 1 | | security-maker | Initial security assessment |
