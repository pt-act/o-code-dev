import type { APIEvent } from "@solidjs/start/server"
import { AuthClient } from "~/context/auth"
import { createRateLimiter } from "../zen/util/rateLimiter"
import { RateLimitError } from "../zen/util/error"

export async function GET(input: APIEvent) {
  const ip = input.request.headers.get("x-real-ip") ?? ""
  const limiter = createRateLimiter("auth_authorize", 30, ip) // 30 auth starts per hour per IP

  try {
    await limiter?.check()
    const result = await AuthClient.authorize(new URL("./callback", input.request.url).toString(), "code")
    await limiter?.track()
    return Response.redirect(result.url, 302)
  } catch (err) {
    if (err instanceof RateLimitError) {
      return new Response(
        JSON.stringify({
          error: err.message,
        }),
        { status: 429, headers: { "Content-Type": "application/json" } },
      )
    }
    throw err
  }
}
