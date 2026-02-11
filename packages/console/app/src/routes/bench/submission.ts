import type { APIEvent } from "@solidjs/start/server"
import { Database } from "@opencode-ai/console-core/drizzle/index.js"
import { BenchmarkTable } from "@opencode-ai/console-core/schema/benchmark.sql.js"
import { Identifier } from "@opencode-ai/console-core/identifier.js"
import { Actor } from "@opencode-ai/console-core/actor.js"
import { withActor } from "~/context/auth.withActor"
import { createRateLimiter } from "../zen/util/rateLimiter"

interface SubmissionBody {
  model: string
  agent: string
  result: string
}

export async function POST(event: APIEvent) {
  const body = (await event.request.json()) as SubmissionBody

  if (!body.model || !body.agent || !body.result) {
    return Response.json({ error: "All fields are required" }, { status: 400 })
  }

  // Basic IP-based rate limiting for benchmark submissions
  const ip = event.request.headers.get("x-real-ip") ?? ""
  const limiter = createRateLimiter("bench_submission", 60, ip) // 60 requests/hour per IP
  await limiter?.check()

  // Restrict benchmark submissions to authenticated actors; only allow admins of the workspace
  // associated with the benchmark request to create entries.
  const workspaceID = event.request.headers.get("x-workspace-id")
  if (!workspaceID) {
    return Response.json({ error: "Missing workspace context" }, { status: 401 })
  }

  await withActor(
    async () => {
      Actor.assertAdmin()
      await Database.use((tx) =>
        tx.insert(BenchmarkTable).values({
          id: Identifier.create("benchmark"),
          model: body.model,
          agent: body.agent,
          result: body.result,
        }),
      )
      await limiter?.track()
    },
    workspaceID,
  )

  return Response.json({ success: true }, { status: 200 })
}
