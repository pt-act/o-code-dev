# O-Code Packages Reference

> Complete reference documentation for all packages in the O-Code monorepo.

---

## Table of Contents

- [Package Overview](#package-overview)
- [Core Packages](#core-packages)
  - [opencode](#opencode)
  - [sdk](#sdk)
  - [plugin](#plugin)
- [Frontend Packages](#frontend-packages)
  - [app](#app)
  - [ui](#ui)
  - [web](#web)
- [Desktop Package](#desktop-package)
- [Cloud Packages](#cloud-packages)
  - [console](#console)
  - [function](#function)
  - [enterprise](#enterprise)
- [Integration Packages](#integration-packages)
  - [vscode](#vscode)
  - [github](#github)
  - [slack](#slack)
- [Utility Packages](#utility-packages)
- [Development](#development)

---

## Package Overview

| Package | npm Name | Description | Type |
|---------|----------|-------------|------|
| `opencode` | `opencode-ai` | Core CLI and server | Published |
| `sdk` | `@opencode-ai/sdk` | TypeScript SDK | Published |
| `plugin` | `@opencode-ai/plugin` | Plugin definitions | Published |
| `app` | `@opencode-ai/app` | Web application | Internal |
| `ui` | `@opencode-ai/ui` | UI component library | Internal |
| `web` | `@opencode-ai/web` | Marketing website | Internal |
| `desktop` | `@opencode-ai/desktop` | Desktop application | Published (binary) |
| `console` | - | Admin console | Internal |
| `function` | - | Cloudflare Workers | Internal |
| `enterprise` | - | Self-hosted solution | Internal |
| `vscode` | `opencode` | VS Code extension | Published |
| `slack` | - | Slack bot | Internal |

---

## Core Packages

### opencode

**npm:** `opencode-ai`  
**Path:** `packages/opencode`

The main O-Code package containing the CLI, server, and TUI.

#### Installation

```bash
npm install -g opencode-ai
# or
bun install -g opencode-ai
```

#### Directory Structure

```
src/
├── acp/            # Agent Client Protocol (Zed integration)
├── agent/          # Agent system & prompts
├── auth/           # Provider authentication
├── bun/            # Bun runtime utilities
├── bus/            # Event bus
├── cli/            # CLI commands
│   └── cmd/tui/    # Terminal UI
├── command/        # Slash commands
├── config/         # Configuration
├── file/           # File operations
├── lsp/            # LSP client
├── mcp/            # MCP client
├── permission/     # Permissions
├── plugin/         # Plugin loader
├── provider/       # AI providers
├── pty/            # PTY management
├── server/         # REST API
├── session/        # Session management
├── steering/       # Steering files
├── tool/           # Built-in tools
└── worktree/       # Git worktrees
```

#### Scripts

```bash
bun dev             # Start development
bun dev .           # Run in repo root
bun dev <path>      # Run in specific directory
bun test            # Run tests
./script/build.ts   # Build standalone binary
```

#### Exports

The package exports both CLI and programmatic APIs:

```typescript
// Server
import { createServer } from "opencode-ai/server"

// SDK (re-exported)
import { createOpencodeClient } from "opencode-ai/sdk"
```

---

### sdk

**npm:** `@opencode-ai/sdk`  
**Path:** `packages/sdk/js`

Auto-generated TypeScript SDK for the O-Code API.

#### Installation

```bash
npm install @opencode-ai/sdk
```

#### Usage

```typescript
import { 
  createOpencode,
  createOpencodeClient,
  createOpencodeServer 
} from "@opencode-ai/sdk"

// Full setup (spawn server + create client)
const { client, server } = await createOpencode({ port: 4096 })

// Connect to existing server
const client = createOpencodeClient({ 
  baseUrl: "http://localhost:4096",
  directory: "/path/to/project"
})

// Spawn server only
const server = await createOpencodeServer({ port: 4096 })
```

#### API Namespaces

| Namespace | Description |
|-----------|-------------|
| `client.session` | Session CRUD, prompts, messages |
| `client.project` | Project management |
| `client.config` | Configuration |
| `client.provider` | AI providers |
| `client.mcp` | MCP servers |
| `client.lsp` | LSP status |
| `client.file` | File operations |
| `client.find` | Search |
| `client.tui` | TUI control |
| `client.auth` | Authentication |
| `client.event` | SSE subscription |

#### Regeneration

```bash
./packages/sdk/js/script/build.ts
```

---

### plugin

**npm:** `@opencode-ai/plugin`  
**Path:** `packages/plugin`

Type definitions and utilities for O-Code plugins.

#### Installation

```bash
npm install @opencode-ai/plugin
```

#### Creating a Plugin

```typescript
import { Plugin, tool } from "@opencode-ai/plugin"

export const MyPlugin: Plugin = async (ctx) => ({
  // Register custom tools
  tool: {
    myTool: tool({
      description: "My custom tool",
      args: {
        input: tool.schema.string().describe("Input value")
      },
      async execute(args, context) {
        return `Result: ${args.input}`
      }
    })
  },
  
  // Handle events
  async event({ event }) {
    console.log("Event:", event.type)
  },
  
  // Modify chat params
  async "chat.params"(input, output) {
    output.temperature = 0.7
  }
})
```

#### Available Hooks

| Hook | Description |
|------|-------------|
| `tool` | Register custom tools |
| `event` | Handle SSE events |
| `config` | Modify configuration |
| `auth` | Custom authentication |
| `chat.message` | Intercept messages |
| `chat.params` | Modify LLM params |
| `permission.ask` | Intercept permissions |
| `tool.execute.before` | Pre-tool hook |
| `tool.execute.after` | Post-tool hook |

---

## Frontend Packages

### app

**npm:** `@opencode-ai/app` (internal)  
**Path:** `packages/app`

SolidJS web application for browser-based access.

#### Development

```bash
bun run --cwd packages/app dev
# Opens at http://localhost:5173
```

#### Key Components

| Component | Description |
|-----------|-------------|
| `PromptInput` | Rich text input for prompts |
| `Terminal` | Ghostty-web terminal |
| `FileTree` | File browser |
| `SessionMessage` | Message display |
| `Dialog*` | Various modal dialogs |

#### Context Providers

| Provider | Description |
|----------|-------------|
| `ServerProvider` | Server connection |
| `SDKProvider` | OpenCode SDK |
| `SyncProvider` | Real-time sync |
| `PermissionProvider` | Permission handling |
| `TerminalProvider` | Terminal state |

---

### ui

**npm:** `@opencode-ai/ui` (internal)  
**Path:** `packages/ui`

Shared UI component library for O-Code applications.

#### Components (40+)

**Layout:**
- `Accordion`, `Card`, `Collapsible`, `Tabs`, `List`

**Forms:**
- `Button`, `Checkbox`, `RadioGroup`, `Select`, `Switch`, `TextField`

**Overlays:**
- `Dialog`, `DropdownMenu`, `Popover`, `Tooltip`, `Toast`

**Display:**
- `Avatar`, `Icon`, `Logo`, `Spinner`, `ProgressCircle`, `Tag`

**Code:**
- `Code`, `Diff`, `DiffChanges`, `Markdown`

**Session:**
- `SessionTurn`, `SessionReview`, `MessagePart`

#### Theming

```typescript
import { ThemeProvider, useTheme } from "@opencode-ai/ui/theme"

// Use in component
const { theme, setTheme } = useTheme()
```

#### Styles

```css
/* Import global styles */
@import "@opencode-ai/ui/styles/base.css";
@import "@opencode-ai/ui/styles/theme.css";
```

---

### web

**npm:** `@opencode-ai/web` (internal)  
**Path:** `packages/web`

Astro-based marketing website with Starlight documentation.

#### Development

```bash
bun run --cwd packages/web dev
```

#### Structure

```
src/
├── content/docs/     # 35+ MDX documentation pages
├── components/       # Astro/Solid components
├── pages/s/          # Session sharing
└── styles/           # Custom CSS
```

#### Documentation Pages

- Getting Started
- Configuration Reference
- Provider Setup
- Tool Documentation
- SDK Reference
- Troubleshooting

---

## Desktop Package

### desktop

**Path:** `packages/desktop`

Tauri-based native desktop application.

#### Development

```bash
bun run --cwd packages/desktop dev
```

> **Note:** Requires [Tauri prerequisites](https://v2.tauri.app/start/prerequisites/)

#### Platform Support

| Platform | Format |
|----------|--------|
| macOS (Apple Silicon) | `.dmg` |
| macOS (Intel) | `.dmg` |
| Windows | NSIS `.exe` |
| Linux | `.deb`, `.rpm`, AppImage |

#### Features

- Native file dialogs
- System notifications
- Auto-updates
- Persistent window state
- Sidecar server management

#### Configuration

```json
// tauri.conf.json
{
  "productName": "O-Code",
  "identifier": "ai.ocode.desktop",
  "plugins": {
    "updater": {
      "pubkey": "..."
    }
  }
}
```

---

## Cloud Packages

### console

**Path:** `packages/console`

Admin dashboard for Zen Mode (O-Code's managed service).

#### Sub-packages

| Package | Description |
|---------|-------------|
| `app` | SolidStart web application |
| `core` | Database schema & business logic |
| `function` | Auth serverless function |
| `mail` | Email templates |
| `resource` | Cloud resource configs |

#### Development

```bash
# Run console app
bun run --cwd packages/console/app dev

# Run migrations
bun run --cwd packages/console/core migrate
```

#### Database Schema

| Table | Description |
|-------|-------------|
| `account` | OAuth accounts |
| `user` | User profiles |
| `workspace` | Workspaces |
| `key` | API keys |
| `billing` | Credits & transactions |
| `model` | Model configurations |
| `provider` | Provider configs |

---

### function

**Path:** `packages/function`

Cloudflare Worker for real-time features.

#### Features

- **SyncServer Durable Object** - WebSocket pub/sub
- **Session Sharing** - Persist to R2
- **GitHub Token Exchange** - App installation tokens

#### API Endpoints

```
GET  /share/:sessionID   # WebSocket connection
POST /share/:sessionID   # Persist session
POST /github/token       # Exchange installation ID for token
```

---

### enterprise

**Path:** `packages/enterprise`

Self-hosted enterprise solution with S3/R2 storage.

#### Features

- S3-compatible storage adapter
- AWS4 request signing
- Self-contained deployment

---

## Integration Packages

### vscode

**Path:** `sdks/vscode`

VS Code extension for IDE integration.

#### Installation

Search "opencode" in VS Code Extensions Marketplace.

#### Commands

| Command | Keybinding | Description |
|---------|------------|-------------|
| Open O-Code | `Cmd+Esc` | Open/focus terminal |
| New Terminal | `Cmd+Shift+Esc` | New terminal |
| Add File | `Cmd+Alt+K` | Insert file reference |

#### Development

```bash
cd sdks/vscode
bun install
bun run compile
# Press F5 in VS Code to debug
```

---

### github

**Path:** `github/`

GitHub Action and bot for repository automation.

#### Action Usage

```yaml
- uses: anomalyco/opencode@v1
  with:
    model: "anthropic/claude-sonnet-4-20250514"
    prompt: "Fix the failing tests"
```

#### Bot Usage

Mention `@opencode` in issues or PRs to trigger the bot.

---

### slack

**Path:** `packages/slack`

Slack bot using @slack/bolt.

#### Setup

```bash
export SLACK_BOT_TOKEN=xoxb-...
export SLACK_APP_TOKEN=xapp-...
bun run --cwd packages/slack start
```

#### Features

- Thread-based sessions
- Real-time streaming
- Tool execution updates

---

## Utility Packages

### util

**Path:** `packages/util`

Shared utilities across packages.

### identity

**Path:** `packages/identity`

Brand assets (logos, icons).

### docs

**Path:** `packages/docs`

Mintlify documentation configuration.

### script

**Path:** `packages/script`

Shared build scripts.

---

## Development

### Monorepo Commands

```bash
# Install all dependencies
bun install

# Start core development
bun dev

# Run specific package
bun run --cwd packages/<name> dev

# Build all packages
bun run build

# Run tests
bun test

# Lint
bun run lint

# Type check
bun run typecheck
```

### Adding a New Package

1. Create directory in `packages/`
2. Add `package.json` with workspace name
3. Configure in `turbo.json` if needed
4. Add to `tsconfig.json` references

### Publishing

```bash
# Generate SDK
./script/generate.ts

# Publish npm packages
./script/publish-start.ts
./script/publish-complete.ts
```

---

## Package Dependencies Graph

```
                    ┌─────────────────────┐
                    │      opencode       │
                    │   (core CLI/server) │
                    └──────────┬──────────┘
                               │
           ┌───────────────────┼───────────────────┐
           │                   │                   │
           ▼                   ▼                   ▼
    ┌─────────────┐    ┌─────────────┐    ┌─────────────┐
    │     sdk     │    │   plugin    │    │     ui      │
    │ (API client)│    │  (types)    │    │(components) │
    └──────┬──────┘    └──────┬──────┘    └──────┬──────┘
           │                  │                   │
           └────────┬─────────┴───────────────────┤
                    │                             │
           ┌────────┴────────┐                    │
           │                 │                    │
           ▼                 ▼                    ▼
    ┌─────────────┐  ┌─────────────┐      ┌─────────────┐
    │   console   │  │   desktop   │      │     app     │
    │  (admin)    │  │  (tauri)    │      │   (web)     │
    └─────────────┘  └─────────────┘      └─────────────┘
```

---

*Last updated: January 2026*
