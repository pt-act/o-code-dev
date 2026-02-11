import type { APIEvent } from "@solidjs/start/server"
import { json } from "@solidjs/router"
import { Database } from "@opencode-ai/console-core/drizzle/index.js"
import { UserTable } from "@opencode-ai/console-core/schema/user.sql.js"
import { Actor } from "@opencode-ai/console-core/actor.js"
import { withActor } from "~/context/auth.withActor"

export async function GET(evt: APIEvent) {
  // Restrict debug endpoint to authenticated admins; require a workspace context header
  const workspaceID = evt.request.headers.get("x-workspace-id")
  if (!workspaceID) {
    return json({ error: "Missing workspace context" }, { status: 401 })
  }

  const data = await withActor(
    async () => {
      Actor.assertAdmin()
      return Database.use(async (tx) => {
        const result = await tx.$count(UserTable)
        return result
      })
    },
    workspaceID,
  )

  return json({ data })
}
