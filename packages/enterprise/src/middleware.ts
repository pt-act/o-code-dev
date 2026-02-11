import { createMiddleware } from "@solidjs/start/middleware"

export default createMiddleware({
  onBeforeResponse({ event, response }) {
    response.headers.set("X-Content-Type-Options", "nosniff")
    response.headers.set("X-Frame-Options", "DENY")
    response.headers.set("Referrer-Policy", "no-referrer-when-downgrade")

    const csp = [
      "default-src 'self'",
      "script-src 'self'",
      "style-src 'self' 'unsafe-inline'",
      "img-src 'self' https: data:",
      "font-src 'self' data:",
      "connect-src 'self'",
      "frame-ancestors 'none'",
      "form-action 'self'",
      "base-uri 'self'",
    ].join("; ")

    response.headers.set("Content-Security-Policy", csp)

    const host = event.request.headers.get("host") ?? ""
    if (!host.startsWith("localhost") && !host.startsWith("127.0.0.1")) {
      response.headers.set("Strict-Transport-Security", "max-age=31536000; includeSubDomains")
    }
  },
})