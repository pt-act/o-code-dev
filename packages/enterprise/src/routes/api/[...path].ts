import type { APIEvent } from "@solidjs/start/server"
import { Hono } from "hono"
import { describeRoute, openAPIRouteHandler, resolver } from "hono-openapi"
import { validator } from "hono-openapi"
import z from "zod"
import { cors } from "hono/cors"
import { Share } from "~/core/share"

const app = new Hono()

// Simple in-memory rate limiter for the enterprise API process lifetime.
// This is per-instance and not globally distributed, but sufficient to reduce abuse.
type RateState = {
  count: number
  resetsAt: number
}

const rateState: Record<string, RateState> = {}

function rateLimit(key: string, limit: number, windowMs: number) {
  const now = Date.now()
  const state = rateState[key] ?? { count: 0, resetsAt: now + windowMs }
  if (now > state.resetsAt) {
    state.count = 0
    state.resetsAt = now + windowMs
  }
  state.count += 1
  rateState[key] = state
  if (state.count > limit) {
    const err = new Error("Rate limit exceeded")
    ;(err as any).status = 429
    throw err
  }
}

app
  .basePath("/api")
  .use(
    cors({
      origin(origin) {
        if (!origin) return
        if (origin === "https://opencode.ai" || origin === "https://console.opencode.ai") return origin
        return
      },
      credentials: true,
    }),
  )
  .get(
    "/doc",
    openAPIRouteHandler(app, {
      documentation: {
        info: {
          title: "Opencode Enterprise API",
          version: "1.0.0",
          description: "Opencode Enterprise API endpoints",
        },
        openapi: "3.1.1",
      },
    }),
  )
  .post(
    "/share",
    describeRoute({
      description: "Create a share",
      operationId: "share.create",
      responses: {
        200: {
          description: "Success",
          content: {
            "application/json": {
              schema: resolver(
                z
                  .object({
                    id: z.string(),
                    url: z.string(),
                    secret: z.string(),
                  })
                  .meta({ ref: "Share" }),
              ),
            },
          },
        },
        429: {
          description: "Too Many Requests",
          content: {
            "application/json": {
              schema: resolver(
                z.object({
                  error: z.string(),
                }),
              ),
            },
          },
        },
      },
    }),
    validator("json", z.object({ sessionID: z.string() })),
    async (c) => {
      const ip = c.req.header("x-forwarded-for") ?? c.req.header("cf-connecting-ip") ?? c.req.header("x-real-ip") ?? ""
      // Limit share creation to 60 requests per hour per IP
      rateLimit(`share_create:${ip}`, 60, 60 * 60 * 1000)

      const body = c.req.valid("json")
      const share = await Share.create({ sessionID: body.sessionID })
      const protocol = c.req.header("x-forwarded-proto") ?? c.req.header("x-forwarded-protocol") ?? "https"
      const host = c.req.header("x-forwarded-host") ?? c.req.header("host")
      return c.json({
        id: share.id,
        secret: share.secret,
        url: `${protocol}://${host}/share/${share.id}`,
      })
    },
  )
  .post(
    "/share/:shareID/sync",
    describeRoute({
      description: "Sync share data",
      operationId: "share.sync",
      responses: {
        200: {
          description: "Success",
          content: {
            "application/json": {
              schema: resolver(z.object({})),
            },
          },
        },
        429: {
          description: "Too Many Requests",
          content: {
            "application/json": {
              schema: resolver(
                z.object({
                  error: z.string(),
                }),
              ),
            },
          },
        },
      },
    }),
    validator("param", z.object({ shareID: z.string() })),
    validator("json", z.object({ secret: z.string(), data: Share.Data.array() })),
    async (c) => {
      const ip = c.req.header("x-forwarded-for") ?? c.req.header("cf-connecting-ip") ?? c.req.header("x-real-ip") ?? ""
      const { shareID } = c.req.valid("param")
      // Limit share sync calls to 300 requests per hour per IP+shareID
      rateLimit(`share_sync:${ip}:${shareID}`, 300, 60 * 60 * 1000)

      const body = c.req.valid("json")
      await Share.sync({
        share: { id: shareID, secret: body.secret },
        data: body.data,
      })
      return c.json({})
    },
  )
  .get(
    "/share/:shareID/data",
    describeRoute({
      description: "Get share data",
      operationId: "share.data",
      responses: {
        200: {
          description: "Success",
          content: {
            "application/json": {
              schema: resolver(z.array(Share.Data)),
            },
          },
        },
      },
    }),
    validator("param", z.object({ shareID: z.string() })),
    async (c) => {
      const { shareID } = c.req.valid("param")
      return c.json(await Share.data(shareID))
    },
  )
  .delete(
    "/share/:shareID",
    describeRoute({
      description: "Remove a share",
      operationId: "share.remove",
      responses: {
        200: {
          description: "Success",
          content: {
            "application/json": {
              schema: resolver(z.object({})),
            },
          },
        },
      },
    }),
    validator("param", z.object({ shareID: z.string() })),
    validator("json", z.object({ secret: z.string() })),
    async (c) => {
      const { shareID } = c.req.valid("param")
      const body = c.req.valid("json")
      await Share.remove({ id: shareID, secret: body.secret })
      return c.json({})
    },
  )

export function GET(event: APIEvent) {
  return app.fetch(event.request)
}

export function POST(event: APIEvent) {
  return app.fetch(event.request)
}

export function PUT(event: APIEvent) {
  return app.fetch(event.request)
}

export async function DELETE(event: APIEvent) {
  return app.fetch(event.request)
}
