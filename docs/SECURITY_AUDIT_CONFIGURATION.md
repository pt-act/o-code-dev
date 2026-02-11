# Configuration and Environment Security Audit Report

**Project:** /workspace/o-code  
**Date:** 2025-01-15  
**Scope:** Environment variables, security headers, API security, database configuration, logging, and error handling

---

## Executive Summary

This audit identified **12 security findings** across configuration and environment handling:

| Severity | Count | Categories |
|----------|-------|------------|
| **HIGH** | 4 | Open CORS, SSL certificate verification disabled, error stack disclosure, default secrets |
| **MEDIUM** | 5 | Missing security headers, rate limiting gaps, sensitive data logging, x-forwarded header trust |
| **LOW** | 3 | Missing request size limits, debug logging, environment variable non-null assertions |

---

## Detailed Findings

### 1. [HIGH] Open CORS Configuration in Enterprise API

**File:** `/workspace/o-code/packages/enterprise/src/routes/api/[...path].ts`  
**Lines:** 13

**Issue:** The enterprise API uses `cors()` with no origin restrictions, allowing any domain to make cross-origin requests.

```typescript
app
  .basePath("/api")
  .use(cors())  // No origin restrictions - allows ALL origins
```

**Risk:** Any website can make authenticated requests to this API on behalf of users (if cookies are used), potentially leading to CSRF attacks.

**Recommendation:**
```typescript
.use(cors({
  origin: ["https://opencode.ai", "https://console.opencode.ai"],
  credentials: true,
}))
```

---

### 2. [HIGH] SSL Certificate Verification Disabled

**File:** `/workspace/o-code/packages/console/core/drizzle.config.ts`  
**Lines:** 16-18

**Issue:** Database SSL connection disables certificate verification, making the connection vulnerable to man-in-the-middle attacks.

```typescript
ssl: {
  rejectUnauthorized: false,  // Disables certificate verification
},
```

**Risk:** An attacker on the network path could intercept and modify database traffic.

**Recommendation:**
```typescript
ssl: {
  rejectUnauthorized: true,
  ca: fs.readFileSync('/path/to/ca-certificate.pem'),  // If custom CA needed
},
```

---

### 3. [HIGH] Stack Trace Disclosure in Error Responses

**File:** `/workspace/o-code/packages/opencode/src/server/server.ts`  
**Lines:** 88-91

**Issue:** When an unhandled error occurs, the full stack trace is returned to clients.

```typescript
const message = err instanceof Error && err.stack ? err.stack : err.toString()
return c.json(new NamedError.Unknown({ message }).toObject(), {
  status: 500,
})
```

**Risk:** Stack traces reveal internal implementation details, file paths, and potentially sensitive information.

**Recommendation:**
```typescript
// Log the full error internally
log.error("unhandled error", { error: err.stack || err.toString() })
// Return generic message to client
return c.json(new NamedError.Unknown({ 
  message: "An internal error occurred" 
}).toObject(), { status: 500 })
```

---

### 4. [HIGH] Secrets with Default "unknown" Values

**File:** `/workspace/o-code/infra/secret.ts`  
**Lines:** 3-4

**Issue:** Secrets are defined with default values of "unknown", which could lead to deployed services running with placeholder credentials.

```typescript
export const SECRET = {
  R2AccessKey: new sst.Secret("R2AccessKey", "unknown"),
  R2SecretKey: new sst.Secret("R2SecretKey", "unknown"),
}
```

**Risk:** If secrets aren't properly configured before deployment, services may run with invalid credentials, potentially failing open or causing unexpected behavior.

**Recommendation:**
- Remove default values or use empty strings that will cause immediate failures
- Add deployment validation to ensure all secrets are properly configured
- Consider using `sst.Secret` without defaults to force configuration

---

### 5. [MEDIUM] Missing Security Headers

**Files:** Server configurations  

**Issue:** No Content Security Policy (CSP), X-Frame-Options, X-Content-Type-Options, or Strict-Transport-Security headers were found in the application code.

**Risk:** 
- No CSP: XSS attacks more impactful
- No X-Frame-Options: Clickjacking attacks possible
- No X-Content-Type-Options: MIME sniffing attacks
- No HSTS: Downgrade attacks on initial connections

**Recommendation:** Add security headers middleware:
```typescript
import { secureHeaders } from "hono/secure-headers"

app.use(secureHeaders({
  contentSecurityPolicy: {
    defaultSrc: ["'self'"],
    scriptSrc: ["'self'"],
    styleSrc: ["'self'", "'unsafe-inline'"],
  },
  xFrameOptions: "DENY",
  xContentTypeOptions: "nosniff",
  strictTransportSecurity: "max-age=31536000; includeSubDomains",
}))
```

---

### 6. [MEDIUM] Rate Limiting Only on Specific Endpoints

**Files:** `/workspace/o-code/packages/console/app/src/routes/zen/util/rateLimiter.ts`

**Issue:** Rate limiting is implemented only for specific model/AI endpoints. Other API endpoints (authentication, share, sync) have no rate limiting.

**Risk:** Brute force attacks, denial of service, and resource exhaustion on unprotected endpoints.

**Recommendation:**
- Implement global rate limiting for all API endpoints
- Add stricter limits for authentication endpoints
- Consider IP-based and user-based limiting

---

### 7. [MEDIUM] Sensitive Auth Response Logging

**File:** `/workspace/o-code/packages/console/function/src/auth.ts`  
**Line:** ~96

**Issue:** The authentication success handler logs the entire response object.

```typescript
async success(ctx, response) {
  console.log(response)  // May contain tokens, user data
```

**Risk:** Authentication tokens or sensitive user data may be exposed in logs.

**Recommendation:**
```typescript
async success(ctx, response) {
  console.log("Auth success for provider:", response.provider)
  // Log only non-sensitive fields
```

---

### 8. [MEDIUM] Trusting X-Forwarded Headers Without Validation

**File:** `/workspace/o-code/packages/enterprise/src/routes/api/[...path].ts`  
**Lines:** 55-56

**Issue:** The application trusts X-Forwarded-* headers directly without validation.

```typescript
const protocol = c.req.header("x-forwarded-proto") ?? c.req.header("x-forwarded-protocol") ?? "https"
const host = c.req.header("x-forwarded-host") ?? c.req.header("host")
```

**Risk:** If the application is directly accessible (not behind a trusted proxy), attackers can spoof these headers to construct malicious URLs.

**Recommendation:**
- Configure trusted proxy settings
- Validate that requests actually come through the expected proxy
- Use a whitelist for allowed hosts

---

### 9. [MEDIUM] Environment Variable Non-Null Assertions

**File:** `/workspace/o-code/sst.config.ts`

**Issue:** Environment variables accessed with non-null assertions may cause runtime crashes if not set.

```typescript
providers: {
  stripe: { apiKey: process.env.STRIPE_SECRET_KEY! },
```

**Risk:** Application may crash on startup if environment variables are missing, with potentially unclear error messages.

**Recommendation:**
```typescript
const stripeKey = process.env.STRIPE_SECRET_KEY
if (!stripeKey) {
  throw new Error("STRIPE_SECRET_KEY environment variable is required")
}
```

---

### 10. [LOW] No Request Body Size Limits

**Files:** API server configurations

**Issue:** No explicit body size limits were found in the API configurations.

**Risk:** Large request bodies could exhaust server memory or cause denial of service.

**Recommendation:**
```typescript
import { bodyLimit } from "hono/body-limit"

app.use(bodyLimit({
  maxSize: 10 * 1024 * 1024, // 10MB
  onError: (c) => c.json({ error: "Request too large" }, 413),
}))
```

---

### 11. [LOW] Debug Console.log Statements in Production Code

**Files:** Multiple files including `/workspace/o-code/packages/slack/src/index.ts`

**Issue:** Debug logging statements checking for sensitive credential presence.

```typescript
console.log("- Bot token present:", !!process.env.SLACK_BOT_TOKEN)
console.log("- Signing secret present:", !!process.env.SLACK_SIGNING_SECRET)
```

**Risk:** While not exposing the actual values, these debug logs may reveal deployment configuration details.

**Recommendation:**
- Use proper logging levels (debug vs info vs warn)
- Ensure debug logs are disabled in production
- Remove or guard startup diagnostic logs

---

### 12. [LOW] .env File Handling

**File:** `/workspace/o-code/.gitignore`

**Status:** ✅ GOOD - `.env` files are properly gitignored

```gitignore
.env
```

**Note:** This is correctly configured but ensure all team members understand:
- Never commit `.env` files
- Use `.env.example` for documentation (without real values)
- Use secure secret management for production

---

## CORS Configuration Analysis

### Main Server (packages/opencode/src/server/server.ts)

The main server has properly configured CORS:

```typescript
cors({
  origin(input) {
    if (!input) return
    if (input.startsWith("http://localhost:")) return input
    if (input.startsWith("http://127.0.0.1:")) return input
    if (input === "tauri://localhost" || input === "http://tauri.localhost") return input
    if (/^https:\/\/([a-z0-9-]+\.)*opencode\.ai$/.test(input)) {
      return input
    }
    if (_corsWhitelist.includes(input)) {
      return input
    }
    return
  },
}),
```

**Status:** ✅ Good - Allows only:
- localhost for development
- Tauri app origins
- *.opencode.ai domains
- Explicitly whitelisted domains

### Enterprise API (packages/enterprise/src/routes/api/[...path].ts)

**Status:** ❌ INSECURE - Uses `cors()` with no restrictions

---

## Recommendations Summary

### Immediate Actions (HIGH Priority)

1. **Fix Enterprise API CORS** - Restrict to specific allowed origins
2. **Enable SSL Certificate Verification** - Set `rejectUnauthorized: true` for database
3. **Sanitize Error Responses** - Never return stack traces to clients
4. **Remove Default Secret Values** - Force explicit secret configuration

### Short-term Actions (MEDIUM Priority)

5. **Add Security Headers** - Implement CSP, X-Frame-Options, HSTS
6. **Implement Global Rate Limiting** - Protect all API endpoints
7. **Clean Up Auth Logging** - Remove sensitive data from logs
8. **Validate Proxy Headers** - Configure trusted proxy settings
9. **Add Environment Variable Validation** - Fail fast with clear errors

### Long-term Actions (LOW Priority)

10. **Add Request Body Size Limits** - Prevent DoS via large payloads
11. **Clean Up Debug Logging** - Use proper log levels
12. **Document Environment Security** - Create security guidelines for deployments

---

## Compliance Considerations

- **OWASP Top 10:** Addresses A05:2021 (Security Misconfiguration)
- **CWE-16:** Configuration issues identified
- **SOC 2:** Logging sensitive data may impact audit requirements

---

*Report generated as part of comprehensive security audit series*
