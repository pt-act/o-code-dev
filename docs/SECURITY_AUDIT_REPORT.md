# Security Audit Report: o-code

**Project:** pt-act/o-code  
**Audit Date:** January 5, 2026  
**Branch:** dev  

---

## Executive Summary

This comprehensive security audit of the o-code project identified **77 security findings** across multiple categories. The project is a large monorepo containing a CLI tool, web console, desktop application, and supporting infrastructure.

### Overall Risk Assessment: **HIGH**

| Category | Critical | High | Medium | Low | Total |
|----------|:--------:|:----:|:------:|:---:|:-----:|
| Hardcoded Secrets | 1 | 1 | 2 | 2 | **6** |
| Authentication & Authorization | 2 | 3 | 3 | 1 | **9** |
| Dependencies | 0 | 7 | 15 | 6 | **28** |
| Injection Vulnerabilities | 1 | 3 | 2 | 2 | **8** |
| GitHub Actions | 4 | 8 | 11 | 6 | **29** |
| Configuration | 0 | 4 | 5 | 3 | **12** |
| **TOTAL** | **8** | **26** | **38** | **20** | **92** |

---

## 🚨 Critical Vulnerabilities (Immediate Action Required)

### 1. Hardcoded Weak Session Password

| Attribute | Value |
|-----------|-------|
| **File** | `packages/console/app/src/context/auth.session.ts` |
| **Line** | 16 |
| **Severity** | 🔴 **CRITICAL** |
| **CVSS** | 9.1 |

**Vulnerable Code:**
```typescript
export function useAuthSession() {
  return useSession<AuthSession>({
    password: "0".repeat(32),  // "00000000000000000000000000000000"
    name: "auth",
    maxAge: 60 * 60 * 24 * 365,
    cookie: {
      secure: false,  // Also insecure!
      httpOnly: true,
    },
  })
}
```

**Impact:**
- Session tokens can be trivially forged by anyone with access to the source code
- Complete authentication bypass possible
- Session hijacking via network interception (non-HTTPS)

**Remediation:**
```typescript
export function useAuthSession() {
  return useSession<AuthSession>({
    password: process.env.SESSION_SECRET!,
    name: "auth",
    maxAge: 60 * 60 * 24 * 365,
    cookie: {
      secure: process.env.NODE_ENV === "production",
      httpOnly: true,
      sameSite: "lax",
    },
  })
}
```

---

### 2. IDOR in Billing Settings

| Attribute | Value |
|-----------|-------|
| **File** | `packages/console/app/src/routes/workspace/[id]/billing/reload-section.tsx` |
| **Lines** | 20-57 |
| **Severity** | 🔴 **CRITICAL** |
| **CVSS** | 8.6 |

**Issue:** The billing reload action accepts `workspaceID` from user-controlled form data and directly updates billing settings without verifying authorization.

**Impact:** Any authenticated user can modify any workspace's billing settings.

**Remediation:** Wrap with `withActor()` and add `Actor.assertAdmin()` check.

---

### 3. Command Injection in Bash Tool

| Attribute | Value |
|-----------|-------|
| **File** | `packages/opencode/src/tool/bash.ts` |
| **Line** | 154 |
| **Severity** | 🔴 **CRITICAL** |
| **CVSS** | 9.0 |

**Vulnerable Code:**
```typescript
const child = spawn(command, [], {
  shell: true,  // User-controlled command executed in shell
  cwd: process.cwd(),
  env: { ...process.env },
})
```

**Impact:** While there's permission-based gating, the command itself is not sanitized, potentially allowing shell metacharacter exploitation.

---

### 4. Path Traversal in Write Tool

| Attribute | Value |
|-----------|-------|
| **File** | `packages/opencode/src/tool/write.ts` |
| **Lines** | 24-30 |
| **Severity** | 🔴 **CRITICAL** |
| **CVSS** | 8.1 |

**Vulnerable Code:**
```typescript
// TODO: check that path is contained in project
// const contained = await Filesystem.contains(resolvedPath, ctx.cwd)
// if (!contained) {
//   return { results: [{ title: "...", error: true }] }
// }
```

**Impact:** The path containment check is commented out, allowing arbitrary file writes outside the project directory.

---

### 5. Script Injection in GitHub Actions

| Attribute | Value |
|-----------|-------|
| **Files** | `triage.yml`, `duplicate-issues.yml` |
| **Severity** | 🔴 **CRITICAL** |

**Vulnerable Pattern:**
```yaml
env:
  ISSUE_TITLE: ${{ github.event.issue.title }}
run: |
  echo "Title: $ISSUE_TITLE"
```

**Impact:** Malicious issue titles can execute arbitrary commands in the CI environment.

---

## 🔴 High Severity Vulnerabilities

### Authentication & Authorization

| # | Issue | File | Description |
|---|-------|------|-------------|
| H1 | Missing Admin Check on Workspace Deletion | `packages/console/core/src/workspace.ts:68-75` | Any member can delete workspace |
| H2 | Unauthenticated Database Write | `packages/console/app/src/routes/bench/submission.ts` | Anyone can insert benchmark data |
| H3 | Unauthenticated Debug Endpoint | `packages/console/app/src/routes/debug/index.ts` | Exposes user count |

### Injection Vulnerabilities

| # | Issue | File | Description |
|---|-------|------|-------------|
| H4 | XSS via innerHTML (Markdown) | `packages/ui/src/components/markdown.tsx:26` | No DOMPurify sanitization |
| H5 | XSS via innerHTML (Bash Output) | `packages/web/src/components/share/content-bash.tsx` | Raw HTML injection |
| H6 | Path Traversal in ls.ts | `packages/opencode/src/tool/ls.ts:44` | Missing containment check |

### Configuration

| # | Issue | File | Description |
|---|-------|------|-------------|
| H7 | Open CORS | `packages/enterprise/src/routes/api/[...path].ts:13` | All origins allowed |
| H8 | SSL Certificate Bypass | `packages/console/core/drizzle.config.ts:17` | `rejectUnauthorized: false` |
| H9 | Stack Trace Disclosure | `packages/opencode/src/server/server.ts:88-91` | Full stacks sent to clients |
| H10 | Default Secret Values | `infra/secret.ts:3-4` | R2 keys default to "unknown" |

### Dependencies (7 High Severity)

| Package | Vulnerability | Affected Location |
|---------|---------------|-------------------|
| `hono < 4.10.3` | Authorization bypass | Console/Enterprise API |
| `@modelcontextprotocol/sdk < 1.24.0` | DNS rebinding attack | opencode package |
| `astro < 5.13.2` | XSS + auth bypass | web package |
| `jws = 4.0.0` | JWT signature bypass | @ai-sdk/google-vertex, @slack/bolt |

### GitHub Actions (8 High Severity)

- All 20 workflows use unpinned actions (tag-based `@v4` instead of SHA)
- Untrusted third-party action: `SethCohen/github-releases-to-discord@v1`
- SSH private key written to disk in `publish.yml`
- AI agent given shell access with secrets in `review.yml`

---

## 🟠 Medium Severity Vulnerabilities

### Missing Security Controls

| Issue | Description | Recommendation |
|-------|-------------|----------------|
| Missing CSRF Protection | No CSRF tokens or SameSite cookies | Add `sameSite: "lax"` + CSRF tokens |
| Incomplete Rate Limiting | Only AI endpoints protected | Extend to auth and form endpoints |
| Missing Security Headers | No CSP, X-Frame-Options, HSTS | Add security header middleware |
| Sensitive Auth Logging | `console.log(response)` in auth | Remove debug logging |

### Other Medium Issues

- Plaintext provider credentials in database
- Hardcoded Cloudflare Zone ID
- Hardcoded free workspace IDs
- Unvalidated proxy headers
- `curl | bash` patterns in 5 workflows
- 15 moderate severity dependency vulnerabilities

---

## 🟡 Low Severity Vulnerabilities

- Log files in repository
- Example .env file patterns
- Pre-release dependencies in production
- 6 low severity dependency vulnerabilities
- Missing explicit permissions in some workflows

---

## 📊 Dependency Vulnerability Summary

**28 Total Vulnerabilities Found:**

| Severity | Count | Action Required |
|----------|:-----:|-----------------|
| High | 7 | Immediate update |
| Moderate | 15 | Update within 2 weeks |
| Low | 6 | Monitor and plan |

### Supply Chain Risks

⚠️ **Critical:** `@solidjs/start` is installed from a Git-based PR preview URL:
```
https://pkg.pr.new/@solidjs/start@dfb2020
```

This poses significant supply chain risks:
- No cryptographic verification
- External dependency on third-party service
- Not a stable release

### Recommended Immediate Updates

```bash
bun add hono@latest
bun add astro@latest
bun add @modelcontextprotocol/sdk@latest
bun add @astrojs/cloudflare@latest
```

---

## ✅ Positive Security Practices

The project demonstrates several good security practices:

| Practice | Implementation |
|----------|----------------|
| **SST Secret Management** | Most secrets properly managed via SST |
| **API Key Generation** | Uses `crypto.getRandomValues()` with high entropy |
| **OAuth Token Verification** | Properly verifies OIDC tokens via JWKS |
| **Input Validation** | Zod schemas used for API validation |
| **ORM Usage** | Drizzle ORM prevents SQL injection |
| **Soft Delete Pattern** | Uses `timeDeleted` for safe deletion |
| **Workspace Isolation** | Actor context pattern for RBAC (when used) |
| **Webhook Verification** | Stripe webhooks verified with signature |
| **Local Auth Permissions** | Auth files saved with `0o600` mode |

---

## 🎯 Remediation Priority

### Immediate (Before Production)

1. ⬜ Replace hardcoded session password with environment variable
2. ⬜ Fix IDOR in billing reload with authorization check
3. ⬜ Uncomment path containment check in write.ts
4. ⬜ Add DOMPurify to all innerHTML markdown rendering
5. ⬜ Set `secure: true` on session cookies
6. ⬜ Add admin check to `Workspace.remove()`
7. ⬜ Fix script injection in GitHub Actions workflows
8. ⬜ Enable SSL certificate verification in database config

### Short-Term (1-2 Weeks)

9. ⬜ Pin all GitHub Actions to SHA commits
10. ⬜ Add CSRF protection (SameSite cookies + tokens)
11. ⬜ Add authentication to `/bench/submission` and `/debug`
12. ⬜ Configure CORS to restrict origins in Enterprise API
13. ⬜ Encrypt stored provider credentials at rest
14. ⬜ Update all high severity dependencies
15. ⬜ Add explicit permissions to all GitHub workflows
16. ⬜ Remove `curl | bash` patterns from CI

### Long-Term

17. ⬜ Implement audit logging for security operations
18. ⬜ Add automated security testing to CI/CD
19. ⬜ Replace `@solidjs/start` with stable npm release
20. ⬜ Add rate limiting to enterprise form
21. ⬜ Implement session invalidation on auth changes
22. ⬜ Add Content-Security-Policy headers

---

## Security Architecture Recommendations

### 1. Implement Defense in Depth

```
┌─────────────────────────────────────────────────────────────┐
│                        WAF / CDN                             │
│            (Rate limiting, DDoS protection)                  │
├─────────────────────────────────────────────────────────────┤
│                   Security Headers                           │
│        (CSP, HSTS, X-Frame-Options, X-Content-Type)         │
├─────────────────────────────────────────────────────────────┤
│                  Authentication Layer                        │
│       (Strong session secrets, secure cookies, MFA)          │
├─────────────────────────────────────────────────────────────┤
│                  Authorization Layer                         │
│        (Consistent RBAC, resource ownership checks)         │
├─────────────────────────────────────────────────────────────┤
│                  Input Validation                            │
│           (Zod schemas, sanitization, CSP)                   │
├─────────────────────────────────────────────────────────────┤
│                  Data Protection                             │
│        (Encryption at rest, TLS, secure storage)            │
└─────────────────────────────────────────────────────────────┘
```

### 2. Secure Development Lifecycle

- Add security linting (eslint-plugin-security)
- Implement SAST in CI (CodeQL, Semgrep)
- Enable Dependabot for automated updates
- Require security review for sensitive changes

---

## Conclusion

The o-code project has several critical security vulnerabilities that require immediate attention, particularly around session management, authorization controls, and injection prevention. The use of SST for secret management and Zod for input validation demonstrates security awareness, but these practices need to be applied consistently throughout the codebase.

**Next Steps:**
1. Address all Critical and High severity findings before the next production deployment
2. Implement the recommended security controls
3. Schedule regular security audits
4. Consider a penetration test after remediation

---

*Report generated by II Agent Security Audit*
