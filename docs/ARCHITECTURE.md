# O-Code Architecture Documentation

> Technical architecture overview of the O-Code AI coding agent monorepo.

---

## Table of Contents

- [Overview](#overview)
- [System Architecture](#system-architecture)
- [Monorepo Structure](#monorepo-structure)
- [Core Packages](#core-packages)
- [Application Packages](#application-packages)
- [Integration Packages](#integration-packages)
- [Infrastructure](#infrastructure)
- [Data Flow](#data-flow)
- [Technology Stack](#technology-stack)

---

## Overview

O-Code is built as a TypeScript-first monorepo with a client/server architecture. The core business logic runs as a server that can be driven by multiple clients (TUI, Web, Desktop, IDE extensions, etc.).

```
┌─────────────────────────────────────────────────────────────────────┐
│                           Clients                                    │
├─────────────┬─────────────┬──────────────┬─────────────┬────────────┤
│     TUI     │   Desktop   │    Web App   │   VS Code   │   Slack    │
│  (OpenTUI)  │   (Tauri)   │  (SolidJS)   │ (Extension) │   (Bolt)   │
└──────┬──────┴──────┬──────┴───────┬──────┴──────┬──────┴──────┬─────┘
       │             │              │             │             │
       └─────────────┴──────────────┼─────────────┴─────────────┘
                                    │
                          ┌─────────▼─────────┐
                          │   REST API + SSE   │
                          │   (Hono Server)    │
                          └─────────┬─────────┘
                                    │
┌───────────────────────────────────▼───────────────────────────────────┐
│                         O-Code Core Server                             │
├───────────────────────────────────────────────────────────────────────┤
│  ┌─────────┐  ┌─────────┐  ┌─────────┐  ┌─────────┐  ┌─────────┐     │
│  │ Session │  │  Agent  │  │ Provider│  │  Tools  │  │   MCP   │     │
│  │ Manager │  │ System  │  │ Router  │  │ Engine  │  │ Client  │     │
│  └─────────┘  └─────────┘  └─────────┘  └─────────┘  └─────────┘     │
│  ┌─────────┐  ┌─────────┐  ┌─────────┐  ┌─────────┐  ┌─────────┐     │
│  │   LSP   │  │ Plugin  │  │  File   │  │   PTY   │  │ Config  │     │
│  │ Manager │  │ System  │  │ System  │  │ Manager │  │ Loader  │     │
│  └─────────┘  └─────────┘  └─────────┘  └─────────┘  └─────────┘     │
└───────────────────────────────────────────────────────────────────────┘
                                    │
                    ┌───────────────┼───────────────┐
                    ▼               ▼               ▼
            ┌─────────────┐ ┌─────────────┐ ┌─────────────┐
            │ AI Providers│ │ MCP Servers │ │ LSP Servers │
            │(Claude, GPT)│ │  (stdio/sse)│ │  (per-lang) │
            └─────────────┘ └─────────────┘ └─────────────┘
```

---

## System Architecture

### Client/Server Model

O-Code operates on a client/server model where:

1. **Server** (`opencode serve`) - Runs the core business logic
   - Manages sessions and message history
   - Routes requests to AI providers
   - Executes tools (bash, edit, read, etc.)
   - Maintains LSP and MCP connections
   - Exposes REST API with SSE for real-time events

2. **Clients** - UI frontends that communicate with the server
   - TUI (default, runs in-process or spawns server)
   - Desktop app (spawns server as sidecar)
   - Web app (connects to existing server)
   - IDE extensions (connect via HTTP)

### Communication Protocols

| Protocol | Usage |
|----------|-------|
| HTTP REST | API requests (CRUD operations) |
| SSE (Server-Sent Events) | Real-time event streaming |
| WebSocket | MCP remote servers, session sync |
| stdio | MCP local servers, LSP servers |
| ACP | Zed editor integration |

---

## Monorepo Structure

```
o-code/
├── packages/           # All packages
│   ├── opencode/       # 🔵 Core package (CLI, server, TUI)
│   ├── app/            # 🟢 Web application (SolidJS)
│   ├── ui/             # 🟢 Shared UI components
│   ├── desktop/        # 🟡 Desktop app (Tauri)
│   ├── console/        # 🟠 Admin console (SolidStart)
│   │   ├── app/        #    Console web app
│   │   ├── core/       #    Database & business logic
│   │   ├── function/   #    Serverless functions
│   │   ├── mail/       #    Email templates
│   │   └── resource/   #    Cloud resource configs
│   ├── sdk/            # 📦 TypeScript SDK
│   ├── plugin/         # 📦 Plugin type definitions
│   ├── web/            # 🌐 Marketing website (Astro)
│   ├── docs/           # 📚 Mintlify documentation
│   ├── enterprise/     # 🏢 Self-hosted enterprise app
│   ├── function/       # ☁️ Cloudflare Workers
│   ├── identity/       # 🎨 Brand assets
│   ├── slack/          # 💬 Slack bot
│   ├── script/         # 🔧 Build scripts
│   ├── extensions/     # 🔌 Extension templates
│   └── util/           # 🛠️ Shared utilities
├── sdks/               # External SDKs
│   └── vscode/         # VS Code extension
├── github/             # GitHub Action
├── infra/              # SST infrastructure
├── docs/               # Project documentation
├── specs/              # Feature specifications
├── nix/                # Nix packaging
└── script/             # Root build scripts
```

### Package Categories

| Category | Packages | Description |
|----------|----------|-------------|
| **Core** | `opencode` | Main CLI and server |
| **Frontend** | `app`, `ui`, `web` | User interfaces |
| **Desktop** | `desktop` | Native application |
| **Cloud** | `console`, `function`, `enterprise` | SaaS infrastructure |
| **SDK** | `sdk`, `plugin` | Developer tools |
| **Integrations** | `slack`, `vscode`, `github` | Third-party integrations |

---

## Core Packages

### packages/opencode

The heart of O-Code - contains the CLI, server, and TUI.

```
packages/opencode/src/
├── acp/            # Agent Client Protocol (Zed)
├── agent/          # Agent definitions & prompts
├── auth/           # Provider authentication
├── bun/            # Bun runtime utilities
├── bus/            # Event bus system
├── cli/            # CLI infrastructure
│   └── cmd/
│       └── tui/    # Terminal UI (SolidJS + OpenTUI)
├── command/        # Slash commands
├── config/         # Configuration loading
├── env/            # Environment management
├── file/           # File operations & ripgrep
├── flag/           # Feature flags
├── format/         # Code formatters
├── global/         # Global paths
├── id/             # ULID generation
├── ide/            # IDE integration
├── installation/   # Version management
├── lsp/            # LSP client
├── mcp/            # MCP client
├── patch/          # Diff/patch utilities
├── permission/     # Tool permissions
├── plugin/         # Plugin system
├── project/        # Project detection
├── provider/       # AI provider SDKs
├── pty/            # PTY management
├── server/         # Hono REST API
├── session/        # Session management
├── share/          # Session sharing
├── shell/          # Shell execution
├── skill/          # Skill system
├── snapshot/       # File snapshots
├── steering/       # Steering files
├── storage/        # Persistent storage
├── tool/           # Built-in tools
├── util/           # Utilities
└── worktree/       # Git worktrees
```

**Key Components:**

| Component | Description |
|-----------|-------------|
| `server/` | Hono-based REST API with OpenAPI spec |
| `session/` | Session lifecycle, message handling, compaction |
| `agent/` | Agent definitions and prompt engineering |
| `provider/` | AI SDK integrations for all providers |
| `tool/` | Built-in tool implementations |
| `mcp/` | Model Context Protocol client |
| `lsp/` | Language Server Protocol manager |
| `cli/cmd/tui/` | Terminal UI built with OpenTUI |

### packages/sdk

Auto-generated TypeScript SDK from OpenAPI specification.

```
packages/sdk/
├── openapi.json        # OpenAPI 3.1.1 spec (~10k lines)
└── js/
    ├── src/
    │   ├── gen/        # Auto-generated code
    │   │   ├── sdk.gen.ts      # OpencodeClient class
    │   │   └── types.gen.ts    # TypeScript types
    │   ├── client.ts   # Client factory
    │   ├── server.ts   # Server spawn utilities
    │   └── index.ts    # Exports
    └── script/
        └── build.ts    # Regeneration script
```

**Generation:** Uses `@hey-api/openapi-ts` to generate from `openapi.json`

### packages/plugin

Plugin type definitions and utilities.

```
packages/plugin/src/
├── index.ts        # Plugin types & hooks
├── tool.ts         # Tool definition helper
├── shell.ts        # BunShell types
└── example.ts      # Example plugin
```

---

## Application Packages

### packages/app

SolidJS web application for browser-based access.

```
packages/app/src/
├── components/         # UI components
│   ├── session/        # Session-specific
│   ├── dialog-*.tsx    # Modal dialogs
│   ├── file-tree.tsx
│   ├── prompt-input.tsx
│   └── terminal.tsx
├── context/            # State providers
│   ├── sdk.tsx         # SDK context
│   ├── sync.tsx        # Real-time sync
│   ├── permission.tsx  # Permission handling
│   └── terminal.tsx    # Terminal state
├── pages/              # Route pages
│   ├── home.tsx
│   ├── session.tsx
│   └── layout.tsx
└── hooks/              # Custom hooks
```

### packages/ui

Shared component library used by app, TUI, and console.

```
packages/ui/src/
├── components/     # 40+ reusable components
│   ├── button.tsx
│   ├── dialog.tsx
│   ├── diff.tsx
│   ├── markdown.tsx
│   ├── session-turn.tsx
│   └── ...
├── context/        # Component contexts
├── hooks/          # Utility hooks
├── pierre/         # Diff worker
├── styles/         # Global CSS
└── theme/          # Theming system
```

### packages/desktop

Tauri-based native desktop application.

```
packages/desktop/
├── src/                    # TypeScript frontend
│   ├── index.tsx           # Platform bindings
│   ├── menu.ts             # Native menu
│   └── updater.ts          # Auto-update
├── src-tauri/              # Rust backend
│   ├── src/
│   │   ├── lib.rs          # Core + sidecar mgmt
│   │   └── main.rs         # Entry point
│   ├── capabilities/       # Security permissions
│   ├── tauri.conf.json     # Dev config
│   └── tauri.prod.conf.json # Prod config
└── scripts/                # Build scripts
```

### packages/web

Astro-based marketing website and documentation.

```
packages/web/src/
├── components/     # Astro/Solid components
│   ├── Hero.astro
│   ├── Header.astro
│   └── share/      # Session sharing
├── content/
│   └── docs/       # 35+ MDX pages
├── pages/
│   └── s/          # Share routes
└── styles/         # Custom CSS
```

---

## Integration Packages

### packages/console

Full-stack admin console for Zen Mode (managed service).

```
packages/console/
├── app/            # SolidStart frontend
│   └── src/
│       ├── routes/     # File-based routing
│       │   ├── workspace/[id]/
│       │   │   ├── billing/
│       │   │   ├── keys/
│       │   │   └── members/
│       │   └── zen/    # Zen API
│       └── context/    # Auth context
├── core/           # Backend logic
│   ├── schema/     # Drizzle schema
│   │   ├── account.sql.ts
│   │   ├── billing.sql.ts
│   │   ├── key.sql.ts
│   │   └── workspace.sql.ts
│   ├── migrations/ # 41 migrations
│   └── *.ts        # Business logic
├── function/       # Serverless
│   └── src/
│       ├── auth.ts         # OpenAuth issuer
│       └── log-processor.ts
├── mail/           # Email templates
│   └── emails/
│       └── InviteEmail.tsx
└── resource/       # Cloud configs
```

### packages/function

Cloudflare Worker with Durable Objects for real-time features.

```
packages/function/src/
└── api.ts      # Hono API
    ├── SyncServer (Durable Object)
    │   ├── WebSocket connections
    │   ├── Publish/subscribe
    │   └── Session persistence (R2)
    └── GitHub token exchange
```

### sdks/vscode

VS Code extension for IDE integration.

```
sdks/vscode/
├── src/
│   └── extension.ts    # Extension code
├── images/             # Icons
└── package.json        # Manifest
```

### github/

GitHub Action and bot for automation.

```
github/
├── action.yml      # Action definition
├── index.ts        # Bot implementation
└── script/         # Build scripts
```

---

## Infrastructure

### SST Configuration

Infrastructure as code using SST (Serverless Stack).

```
infra/
├── app.ts          # Main API & web
├── console.ts      # Console infrastructure
├── enterprise.ts   # Enterprise deployment
├── secret.ts       # Secret management
└── stage.ts        # Environment config
```

**Deployment Targets:**
- **Cloudflare Workers** - API, auth, functions
- **Cloudflare Pages** - Static sites
- **PlanetScale** - Serverless MySQL
- **Cloudflare R2** - Object storage
- **Cloudflare KV** - Session storage

### Environment Stages

| Stage | Domain | Description |
|-------|--------|-------------|
| `production` | `opencode.ai` | Production |
| `dev` | `dev.opencode.ai` | Development |
| `[custom]` | `[custom].dev.opencode.ai` | Preview |

---

## Data Flow

### Session Lifecycle

```
┌──────────────────────────────────────────────────────────────┐
│                        Session Lifecycle                      │
└──────────────────────────────────────────────────────────────┘

1. CREATE SESSION
   Client ──POST /session──► Server
                              │
                              ├─► Initialize session state
                              ├─► Load project context
                              └─► Return session ID

2. SEND MESSAGE
   Client ──POST /session/:id/prompt──► Server
                                          │
                    ┌─────────────────────┴─────────────────────┐
                    ▼                                           │
              Load Steering                                     │
              & Agent Config                                    │
                    │                                           │
                    ▼                                           │
              Build System                                      │
              Prompt                                            │
                    │                                           │
                    ▼                                           │
              Route to ◄──────────────────────────────────────┐│
              Provider                                        ││
                    │                                         ││
                    ▼                                         ││
              Stream ──────► SSE Events ──────► Client        ││
              Response                                        ││
                    │                                         ││
                    ▼                                         ││
              Tool Call? ─── Yes ──► Execute Tool ────────────┘│
                    │                     │                    │
                    No                    ▼                    │
                    │              Request Permission?         │
                    ▼                     │                    │
              Done ◄───── No ◄── Yes ─► ASK ──► Client        │
                                                ▼              │
                                          Approved? ──────────┘
```

### Tool Execution Flow

```
Tool Request from AI
        │
        ▼
┌───────────────────┐
│ Permission Check  │
├───────────────────┤
│  allow: proceed   │
│  deny: reject     │
│  ask: prompt user │
└───────────────────┘
        │
        ▼ (if allowed)
┌───────────────────┐
│ Tool Hooks        │
│ (before execute)  │
└───────────────────┘
        │
        ▼
┌───────────────────┐
│ Execute Tool      │
├───────────────────┤
│  bash: PTY spawn  │
│  edit: apply diff │
│  read: file read  │
│  write: file write│
│  glob/grep: search│
└───────────────────┘
        │
        ▼
┌───────────────────┐
│ Tool Hooks        │
│ (after execute)   │
└───────────────────┘
        │
        ▼
Return Result to AI
```

---

## Technology Stack

### Runtime & Languages

| Technology | Usage |
|------------|-------|
| **Bun** | Package manager, runtime, bundler |
| **TypeScript** | Primary language (strict mode) |
| **Rust** | Desktop app backend (Tauri) |
| **SQL** | Database (PlanetScale/MySQL) |

### Frontend Stack

| Technology | Usage |
|------------|-------|
| **SolidJS** | UI framework (reactive) |
| **Tailwind CSS** | Styling |
| **OpenTUI** | Terminal UI framework |
| **Astro** | Static site generation |
| **Starlight** | Documentation theme |
| **Vite** | Build tooling |

### Backend Stack

| Technology | Usage |
|------------|-------|
| **Hono** | HTTP framework |
| **Drizzle ORM** | Database access |
| **Zod** | Schema validation |
| **OpenAuth** | Authentication |

### AI & Protocols

| Technology | Usage |
|------------|-------|
| **Vercel AI SDK** | AI provider abstraction |
| **MCP SDK** | Model Context Protocol |
| **LSP** | Language Server Protocol |
| **ACP** | Agent Client Protocol (Zed) |

### Cloud & Infrastructure

| Technology | Usage |
|------------|-------|
| **Cloudflare Workers** | Edge compute |
| **Cloudflare Pages** | Static hosting |
| **Cloudflare R2** | Object storage |
| **Cloudflare KV** | Key-value storage |
| **PlanetScale** | Serverless MySQL |
| **SST** | Infrastructure as code |
| **Tauri** | Desktop framework |

### Development Tools

| Tool | Usage |
|------|-------|
| **Turbo** | Monorepo task runner |
| **Biome** | Linting & formatting |
| **Jest** | Testing |
| **esbuild** | Fast bundling |

---

## Key Design Decisions

### 1. Client/Server Architecture
Enables multiple clients to drive the same O-Code instance, supporting use cases like mobile remote control.

### 2. SolidJS Over React
Chosen for its fine-grained reactivity, smaller bundle size, and performance in both TUI and web contexts.

### 3. Bun-First Development
Leverages Bun's speed for development, testing, and production builds while maintaining Node.js compatibility.

### 4. Auto-Generated SDK
The SDK is generated from OpenAPI spec ensuring API and client stay in sync automatically.

### 5. Edge-First Deployment
Cloudflare Workers provide low-latency, globally distributed infrastructure.

### 6. Plugin Architecture
Allows extending O-Code without forking, using a well-defined hook system.

---

*Last updated: January 2026*