# O-Code SDK Documentation

> Complete guide to using the O-Code TypeScript SDK for programmatic integration.

---

## Table of Contents

- [Installation](#installation)
- [Quick Start](#quick-start)
- [Client Setup](#client-setup)
- [Session Management](#session-management)
- [Sending Prompts](#sending-prompts)
- [Streaming Events](#streaming-events)
- [Tool Management](#tool-management)
- [File Operations](#file-operations)
- [Configuration](#configuration)
- [Provider Management](#provider-management)
- [MCP Integration](#mcp-integration)
- [TUI Control](#tui-control)
- [Authentication](#authentication)
- [Type Reference](#type-reference)
- [Examples](#examples)

---

## Installation

```bash
npm install @opencode-ai/sdk
# or
bun add @opencode-ai/sdk
# or
pnpm add @opencode-ai/sdk
```

---

## Quick Start

```typescript
import { createOpencode } from "@opencode-ai/sdk"

async function main() {
  // Spawn server and create client
  const { client, server } = await createOpencode()

  // Create a session
  const session = await client.session.create()
  
  // Send a prompt
  const response = await client.session.prompt({
    path: { id: session.data.id },
    body: {
      parts: [
        { type: "text", text: "Hello! What can you help me with?" }
      ]
    }
  })

  console.log("Response:", response.data)

  // Clean up
  server.close()
}

main()
```

---

## Client Setup

### Full Setup (Spawn Server + Client)

```typescript
import { createOpencode } from "@opencode-ai/sdk"

const { client, server } = await createOpencode({
  port: 4096,           // Server port (default: 4096)
  hostname: "127.0.0.1", // Server hostname
  timeout: 5000,        // Startup timeout in ms
  config: {             // Optional config overrides
    model: "anthropic/claude-sonnet-4-20250514"
  }
})

// When done
server.close()
```

### Connect to Existing Server

```typescript
import { createOpencodeClient } from "@opencode-ai/sdk"

const client = createOpencodeClient({
  baseUrl: "http://localhost:4096",
  directory: "/path/to/project"  // Sets x-opencode-directory header
})
```

### Spawn Server Only

```typescript
import { createOpencodeServer } from "@opencode-ai/sdk"

const server = await createOpencodeServer({
  port: 4096,
  hostname: "127.0.0.1",
  signal: abortController.signal
})

console.log("Server URL:", server.url)

// Later
server.close()
```

### Spawn TUI Only

```typescript
import { createOpencodeTui } from "@opencode-ai/sdk"

// Spawns TUI with stdio: "inherit"
const tui = createOpencodeTui({
  port: 4096
})
```

---

## Session Management

### Create Session

```typescript
const session = await client.session.create()
console.log("Session ID:", session.data.id)
console.log("Session Title:", session.data.title)
```

### List Sessions

```typescript
const sessions = await client.session.list()
for (const session of sessions.data) {
  console.log(`${session.id}: ${session.title}`)
}
```

### Get Session

```typescript
const session = await client.session.get({
  path: { id: "session_id" }
})
```

### Update Session

```typescript
await client.session.update({
  path: { id: "session_id" },
  body: {
    title: "New Title"
  }
})
```

### Delete Session

```typescript
await client.session.delete({
  path: { id: "session_id" }
})
```

### Fork Session

```typescript
const forked = await client.session.fork({
  path: { id: "session_id" }
})
console.log("Forked session:", forked.data.id)
```

### Get Session Messages

```typescript
const messages = await client.session.messages({
  path: { id: "session_id" }
})

for (const msg of messages.data) {
  console.log(`[${msg.role}]:`, msg.parts)
}
```

### Get Session Diff

```typescript
const diff = await client.session.diff({
  path: { id: "session_id" }
})

console.log("Files changed:", diff.data.files)
```

### Share Session

```typescript
const share = await client.session.share({
  path: { id: "session_id" }
})
console.log("Share URL:", share.data.url)

// Unshare
await client.session.unshare({
  path: { id: "session_id" }
})
```

### Revert/Unrevert

```typescript
// Undo last change
await client.session.revert({
  path: { id: "session_id" }
})

// Redo undone change
await client.session.unrevert({
  path: { id: "session_id" }
})
```

---

## Sending Prompts

### Basic Text Prompt

```typescript
await client.session.prompt({
  path: { id: session.data.id },
  body: {
    parts: [
      { type: "text", text: "Explain this codebase" }
    ]
  }
})
```

### Prompt with File Context

```typescript
await client.session.prompt({
  path: { id: session.data.id },
  body: {
    parts: [
      { 
        type: "file", 
        mime: "text/plain", 
        url: "file://src/index.ts" 
      },
      { 
        type: "text", 
        text: "Write tests for this file" 
      }
    ]
  }
})
```

### Prompt with Image

```typescript
await client.session.prompt({
  path: { id: session.data.id },
  body: {
    parts: [
      { 
        type: "image", 
        mime: "image/png", 
        url: "file://screenshot.png" 
      },
      { 
        type: "text", 
        text: "What does this screenshot show?" 
      }
    ]
  }
})
```

### Async Prompt (Non-blocking)

```typescript
// Start prompt without waiting
await client.session.promptAsync({
  path: { id: session.data.id },
  body: {
    parts: [{ type: "text", text: "Long running task..." }]
  }
})

// Listen for completion via events
```

### Abort Prompt

```typescript
await client.session.abort({
  path: { id: session.data.id }
})
```

### Session Status

```typescript
const status = await client.session.status({
  path: { id: session.data.id }
})

console.log("Busy:", status.data.busy)
console.log("Model:", status.data.model)
```

---

## Streaming Events

### Subscribe to Global Events

```typescript
const stream = await client.global.event()

for await (const event of stream.data) {
  switch (event.type) {
    case "session.created":
      console.log("New session:", event.properties.sessionID)
      break
    case "session.updated":
      console.log("Session updated:", event.properties.sessionID)
      break
    case "message.part.updated":
      console.log("Part update:", event.properties)
      break
  }
}
```

### Subscribe to Session Events

```typescript
const stream = await client.event.subscribe({
  path: { id: session.data.id }
})

for await (const event of stream.data) {
  if (event.type === "message.part.updated") {
    const part = event.properties.part
    if (part.type === "text") {
      process.stdout.write(part.text)
    }
  }
}
```

### Event Types

| Event | Description |
|-------|-------------|
| `session.created` | New session created |
| `session.updated` | Session metadata changed |
| `session.deleted` | Session deleted |
| `message.created` | New message added |
| `message.updated` | Message modified |
| `message.part.created` | New message part |
| `message.part.updated` | Part content updated |
| `tool.started` | Tool execution started |
| `tool.completed` | Tool execution finished |
| `permission.requested` | Permission needed |
| `permission.resolved` | Permission granted/denied |

---

## Tool Management

### List Available Tools

```typescript
const tools = await client.tool.list()

for (const tool of tools.data) {
  console.log(`${tool.name}: ${tool.description}`)
}
```

### Get Tool IDs

```typescript
const ids = await client.tool.ids()
console.log("Available tools:", ids.data)
```

---

## File Operations

### List Files

```typescript
const files = await client.file.list({
  query: {
    path: "src",
    depth: 2
  }
})

for (const file of files.data) {
  console.log(`${file.type}: ${file.path}`)
}
```

### Read File

```typescript
const content = await client.file.read({
  query: {
    path: "src/index.ts"
  }
})

console.log(content.data.content)
```

### File Status

```typescript
const status = await client.file.status({
  query: {
    path: "src/index.ts"
  }
})

console.log("Exists:", status.data.exists)
console.log("Type:", status.data.type)
```

---

## Configuration

### Get Configuration

```typescript
const config = await client.config.get()
console.log("Model:", config.data.model)
console.log("Theme:", config.data.theme)
```

### Update Configuration

```typescript
await client.config.update({
  body: {
    model: "anthropic/claude-sonnet-4-20250514",
    theme: "dracula"
  }
})
```

### Get Providers Config

```typescript
const providers = await client.config.providers()
for (const [name, config] of Object.entries(providers.data)) {
  console.log(`${name}:`, config.models)
}
```

---

## Provider Management

### List Providers

```typescript
const providers = await client.provider.list()

for (const provider of providers.data) {
  console.log(`${provider.name}: ${provider.models.length} models`)
}
```

### Authenticate Provider

```typescript
await client.provider.auth({
  path: { provider: "anthropic" },
  body: {
    apiKey: "sk-ant-..."
  }
})
```

### OAuth Flow

```typescript
// Start OAuth
const auth = await client.provider.oauth.authorize({
  path: { provider: "github-copilot" }
})

console.log("Visit:", auth.data.url)

// After user authorization
await client.provider.oauth.callback({
  path: { provider: "github-copilot" },
  query: {
    code: "authorization_code"
  }
})
```

---

## MCP Integration

### Get MCP Status

```typescript
const status = await client.mcp.status()

for (const [name, server] of Object.entries(status.data)) {
  console.log(`${name}: ${server.status}`)
}
```

### Add MCP Server

```typescript
await client.mcp.add({
  body: {
    name: "my-server",
    type: "local",
    command: ["node", "server.js"]
  }
})
```

### Connect/Disconnect

```typescript
// Connect
await client.mcp.connect({
  path: { name: "my-server" }
})

// Disconnect
await client.mcp.disconnect({
  path: { name: "my-server" }
})
```

### MCP OAuth

```typescript
// Start OAuth for remote MCP server
const auth = await client.mcp.auth.authorize({
  path: { name: "remote-server" }
})

// Handle callback
await client.mcp.auth.callback({
  path: { name: "remote-server" },
  query: { code: "..." }
})
```

---

## TUI Control

Control the TUI from external applications.

### Prompt Manipulation

```typescript
// Append text to prompt
await client.tui.appendPrompt({
  body: { text: "@file.ts " }
})

// Submit current prompt
await client.tui.submitPrompt()

// Clear prompt
await client.tui.clearPrompt()
```

### UI Actions

```typescript
// Open dialogs
await client.tui.openHelp()
await client.tui.openSessions()
await client.tui.openThemes()
await client.tui.openModels()

// Execute command
await client.tui.executeCommand({
  body: { command: "session_new" }
})

// Show toast
await client.tui.showToast({
  body: {
    message: "Hello from SDK!",
    type: "success"
  }
})
```

---

## Authentication

### Set Provider Auth

```typescript
await client.auth.set({
  body: {
    provider: "anthropic",
    key: "sk-ant-..."
  }
})
```

### Remove Auth

```typescript
await client.auth.remove({
  path: { provider: "anthropic" }
})
```

### Start Interactive Auth

```typescript
const auth = await client.auth.start({
  body: { provider: "zen" }
})

console.log("Auth URL:", auth.data.url)
```

### Zen Authentication

```typescript
await client.auth.authenticate({
  body: {
    type: "zen",
    credentials: { token: "..." }
  }
})
```

---

## Type Reference

### Message Types

```typescript
type Message = {
  id: string
  role: "user" | "assistant"
  parts: Part[]
  createdAt: string
}

type Part = 
  | TextPart 
  | FilePart 
  | ImagePart 
  | ToolPart 
  | ReasoningPart

type TextPart = {
  type: "text"
  text: string
}

type FilePart = {
  type: "file"
  mime: string
  url: string
  filename?: string
}

type ToolPart = {
  type: "tool"
  id: string
  name: string
  state: ToolState
  input: unknown
  output?: string
}
```

### Session Types

```typescript
type Session = {
  id: string
  title: string
  createdAt: string
  updatedAt: string
  model?: string
  agent?: string
  shared?: boolean
  shareUrl?: string
}
```

### Provider Types

```typescript
type Provider = {
  id: string
  name: string
  models: Model[]
  authenticated: boolean
}

type Model = {
  id: string
  name: string
  provider: string
  contextWindow: number
  supportsImages: boolean
  supportsStreaming: boolean
}
```

### Event Types

```typescript
type Event = {
  type: string
  properties: Record<string, unknown>
  timestamp: string
}
```

---

## Examples

### Interactive Chat Bot

```typescript
import { createOpencode } from "@opencode-ai/sdk"
import * as readline from "readline"

async function chatBot() {
  const { client, server } = await createOpencode()
  const session = await client.session.create()
  
  const rl = readline.createInterface({
    input: process.stdin,
    output: process.stdout
  })

  console.log("Chat started. Type 'exit' to quit.\n")

  const askQuestion = () => {
    rl.question("You: ", async (input) => {
      if (input.toLowerCase() === "exit") {
        server.close()
        rl.close()
        return
      }

      // Send message
      await client.session.prompt({
        path: { id: session.data.id },
        body: {
          parts: [{ type: "text", text: input }]
        }
      })

      // Get response
      const messages = await client.session.messages({
        path: { id: session.data.id }
      })

      const lastMessage = messages.data[messages.data.length - 1]
      if (lastMessage.role === "assistant") {
        for (const part of lastMessage.parts) {
          if (part.type === "text") {
            console.log("\nAssistant:", part.text, "\n")
          }
        }
      }

      askQuestion()
    })
  }

  askQuestion()
}

chatBot()
```

### Streaming Response Handler

```typescript
import { createOpencode } from "@opencode-ai/sdk"

async function streamingExample() {
  const { client, server } = await createOpencode()
  const session = await client.session.create()

  // Start streaming in background
  const eventPromise = (async () => {
    const stream = await client.event.subscribe({
      path: { id: session.data.id }
    })

    for await (const event of stream.data) {
      if (event.type === "message.part.updated") {
        const part = event.properties.part
        if (part.type === "text") {
          process.stdout.write(part.text)
        }
      }
    }
  })()

  // Send prompt
  await client.session.promptAsync({
    path: { id: session.data.id },
    body: {
      parts: [{ type: "text", text: "Write a poem about coding" }]
    }
  })

  // Wait for completion
  await eventPromise
  
  server.close()
}

streamingExample()
```

### Code Review Automation

```typescript
import { createOpencode } from "@opencode-ai/sdk"

async function reviewCode(filePath: string) {
  const { client, server } = await createOpencode()

  try {
    const session = await client.session.create()

    await client.session.prompt({
      path: { id: session.data.id },
      body: {
        parts: [
          { type: "file", mime: "text/plain", url: `file://${filePath}` },
          { type: "text", text: `
            Review this code and provide:
            1. Potential bugs or issues
            2. Performance improvements
            3. Code style suggestions
            4. Security considerations
          `}
        ]
      }
    })

    // Wait for completion
    let status = await client.session.status({
      path: { id: session.data.id }
    })

    while (status.data.busy) {
      await new Promise(r => setTimeout(r, 500))
      status = await client.session.status({
        path: { id: session.data.id }
      })
    }

    // Get review
    const messages = await client.session.messages({
      path: { id: session.data.id }
    })

    const review = messages.data
      .filter(m => m.role === "assistant")
      .flatMap(m => m.parts)
      .filter(p => p.type === "text")
      .map(p => p.text)
      .join("\n")

    return review
  } finally {
    server.close()
  }
}

// Usage
const review = await reviewCode("src/index.ts")
console.log(review)
```

### Batch File Processing

```typescript
import { createOpencode } from "@opencode-ai/sdk"
import { glob } from "glob"

async function processFiles(pattern: string, prompt: string) {
  const { client, server } = await createOpencode()
  const files = await glob(pattern)
  const results = []

  try {
    for (const file of files) {
      console.log(`Processing: ${file}`)
      
      const session = await client.session.create()

      await client.session.prompt({
        path: { id: session.data.id },
        body: {
          parts: [
            { type: "file", mime: "text/plain", url: `file://${file}` },
            { type: "text", text: prompt }
          ]
        }
      })

      // Wait for completion
      let status = await client.session.status({
        path: { id: session.data.id }
      })

      while (status.data.busy) {
        await new Promise(r => setTimeout(r, 500))
        status = await client.session.status({
          path: { id: session.data.id }
        })
      }

      const messages = await client.session.messages({
        path: { id: session.data.id }
      })

      results.push({
        file,
        result: messages.data
      })
    }

    return results
  } finally {
    server.close()
  }
}

// Usage
const results = await processFiles(
  "src/**/*.ts",
  "Add JSDoc comments to all exported functions"
)
```

---

## Error Handling

```typescript
import { createOpencodeClient } from "@opencode-ai/sdk"

const client = createOpencodeClient({ baseUrl: "http://localhost:4096" })

try {
  const session = await client.session.get({
    path: { id: "invalid-id" }
  })
} catch (error) {
  if (error.response?.status === 404) {
    console.log("Session not found")
  } else if (error.response?.status === 401) {
    console.log("Unauthorized")
  } else {
    console.error("Error:", error.message)
  }
}
```

---

## Best Practices

1. **Always close the server** when done to free resources
2. **Use streaming** for real-time feedback on long operations
3. **Handle errors** gracefully with try/catch
4. **Reuse sessions** when possible to maintain context
5. **Set timeouts** for long-running operations
6. **Use abort signals** to cancel operations cleanly

---

*Last updated: January 2026*
