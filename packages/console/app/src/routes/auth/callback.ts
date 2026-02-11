import { redirect } from "@solidjs/router"
import type { APIEvent } from "@solidjs/start/server"
import { AuthClient } from "~/context/auth"
import { useAuthSession } from "~/context/auth.session"
import { createRateLimiter } from "../zen/util/rateLimiter"
import { RateLimitError } from "../zen/util/error"

export async function GET(input: APIEvent) {
  const url = new URL(input.request.url)
  const ip = input.request.headers.get("x-real-ip") ?? ""
  const limiter = createRateLimiter("auth_callback", 60, ip) // 60 callbacks per hour per IP

  try {
    await limiter?.check()

    const code = url.searchParams.get("code")
    if (!code) throw new Error("No code found")
    const result = await AuthClient.exchange(code, `${url.origin}${url.pathname}`)
    if (result.err) throw new Error(result.err.message)
    const decoded = AuthClient.decode(result.tokens.access, {} as any)
    if (decoded.err) throw new Error(decoded.err.message)
    const session = await useAuthSession()
    const id = decoded.subject.properties.accountID
    await session.update((value) => {
      return {
        ...value,
        account: {
          ...value.account,
          [id]: {
            id,
            email: decoded.subject.properties.email,
          },
        },
        current: id,
      }
    })

    await limiter?.track()
    return redirect("/auth")
  } catch (e: any) {
    if (e instanceof RateLimitError) {
      return new Response(
        JSON.stringify({
          error: e.message,
          cause: Object.fromEntries(url.searchParams.entries()),
        }),
        { status: 429, headers: { "Content-Type": "application/json" } },
      )
    }

    return new Response(
      JSON.stringify({
        error: e.message,
        cause: Object.fromEntries(url.searchParams.entries()),
      }),
      { status: 500 },
    )
  }
}
