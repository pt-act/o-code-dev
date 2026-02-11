# O-Code Features Documentation

> Comprehensive documentation of all features available in O-Code, the open source AI coding agent.

---

## Table of Contents

- [Overview](#overview)
- [Core Features](#core-features)
  - [Agent System](#agent-system)
  - [AI Provider Support](#ai-provider-support)
  - [Built-in Tools](#built-in-tools)
  - [Session Management](#session-management)
  - [Permission System](#permission-system)
  - [Steering Files](#steering-files)
- [MCP (Model Context Protocol)](#mcp-model-context-protocol)
- [LSP Integration](#lsp-integration)
- [Plugin System](#plugin-system)
- [Interfaces](#interfaces)
  - [Terminal UI (TUI)](#terminal-ui-tui)
  - [CLI Commands](#cli-commands)
  - [Desktop Application](#desktop-application)
  - [Web Application](#web-application)
- [Integrations](#integrations)
  - [VS Code Extension](#vs-code-extension)
  - [GitHub Action & Bot](#github-action--bot)
  - [Slack Bot](#slack-bot)
  - [Zed Editor (ACP)](#zed-editor-acp)
- [SDK & API](#sdk--api)
- [Enterprise & Cloud](#enterprise--cloud)
  - [Zen Mode](#zen-mode)
  - [Console Dashboard](#console-dashboard)
- [Configuration](#configuration)

---

## Overview

O-Code is a powerful, open-source AI coding agent that provides an intelligent assistant for software development. It features:

- **100% Open Source** - Full transparency and community-driven development
- **Provider Agnostic** - Works with Claude, OpenAI, Google, or local models
- **Multiple Interfaces** - TUI, Desktop, Web, and IDE integrations
- **Extensible Architecture** - Plugin system and MCP support
- **Client/Server Architecture** - Drive O-Code remotely from any client

---

## Core Features

### Agent System

O-Code includes multiple built-in agents optimized for different tasks:

| Agent | Mode | Description |
|-------|------|-------------|
| **build** | Primary | Full-access agent for development work with file editing and command execution |
| **plan** | Primary | Read-only agent for analysis and code exploration; denies edits by default |
| **general** | Subagent | Complex searches and multi-step tasks; invoked via `@general` |
| **explore** | Internal | Codebase exploration |
| **compaction** | Internal | Session context summarization |
| **title** | Internal | Session title generation |
| **summary** | Internal | Content summarization |

**Custom Agents:**
- Define custom agents via markdown files in `.opencode/agent/` directories
- AI-assisted agent generation from natural language descriptions
- Per-agent permissions and model configuration
- Switch agents using the `Tab` key in TUI

### AI Provider Support

O-Code supports extensive AI model providers via the Vercel AI SDK:

**Tier 1 - Full Support:**
- **Anthropic** - Claude models with extended thinking support
- **OpenAI** - GPT-4, GPT-4o, o1 models
- **Google** - Gemini models (standard and Vertex AI)

**Tier 2 - Standard Support:**
- Amazon Bedrock (with regional model prefixing)
- Azure OpenAI and Azure Cognitive Services
- GitHub Copilot (standard and Enterprise)
- OpenRouter
- Groq
- Mistral
- xAI (Grok)

**Tier 3 - Community Support:**
- Cerebras, Cohere, DeepInfra
- TogetherAI, Perplexity, Vercel
- Custom providers via `@ai-sdk/openai-compatible`

**Features:**
- Model variants for reasoning effort control
- Automatic provider detection from environment variables
- BYOK (Bring Your Own Key) support

### Built-in Tools

O-Code provides a comprehensive set of built-in tools:

| Tool | Description |
|------|-------------|
| `bash` | Execute shell commands with PTY support for interactive sessions |
| `read` | Read file contents with line number support |
| `edit` | Precise text replacement in files with diff preview |
| `write` | Create new files |
| `glob` | Find files by pattern (e.g., `**/*.ts`) |
| `grep` | Search file contents using ripgrep |
| `task` | Spawn subagent tasks for parallel work |
| `todowrite` / `todoread` | Manage todo lists within sessions |
| `webfetch` | Fetch and parse web content |
| `websearch` | Web search integration |
| `codesearch` | Code-specific search |
| `lsp` | Language Server Protocol operations (experimental) |
| `batch` | Batch operations (experimental) |

### Session Management

Sessions are the core unit of work in O-Code:

- **Creation & Forking** - Create new sessions or fork existing ones
- **Message History** - Full history with streaming support
- **Session Sharing** - Share sessions with public URLs
- **Automatic Compaction** - Summarize when context limit is reached
- **Undo/Redo** - Revert/unrevert support with file snapshots
- **Session Diffing** - Track file changes across a session
- **Todo Tracking** - Per-session todo lists
- **Export/Import** - Session data portability

### Permission System

Fine-grained control over tool access:

**Permission Modes:**
- `allow` - Automatically approve
- `deny` - Automatically reject
- `ask` - Prompt for each request

**Features:**
- Per-tool permissions (bash, edit, read, write)
- Per-file-pattern permissions (e.g., deny `*.env`)
- Built-in protection for sensitive files
- External directory access protection
- "Doom loop" detection (repeated failed attempts)
- Configurable per agent or globally

**Example Configuration:**
```json
{
  "permission": {
    "bash": "ask",
    "edit": { "*": "allow", "*.env": "deny" },
    "doom_loop": "ask"
  }
}
```

### Steering Files

Custom instructions for the AI via markdown files:

**Locations:**
- **Global**: `~/.config/opencode/steering/`
- **Workspace**: `.opencode/steering/`
- **Legacy**: `AGENTS.md` files

**Foundational Files:**
- `product.md` - Product context and goals
- `tech.md` - Technology stack and conventions
- `structure.md` - Codebase architecture

**Features:**
- File references with `#[[file:path/to/file]]` syntax
- Glob pattern support: `[](mdc:src/**/*.ts)`
- Hierarchical loading from root to current directory
- CLI management: `opencode steer --new`, `opencode steer --suggest`

---

## MCP (Model Context Protocol)

O-Code provides full MCP client support for extending capabilities:

**Local MCP Servers:**
```json
{
  "mcp": {
    "my-server": {
      "type": "local",
      "command": ["node", "server.js"],
      "args": ["--port", "3000"],
      "env": { "DEBUG": "true" }
    }
  }
}
```

**Remote MCP Servers:**
```json
{
  "mcp": {
    "remote-server": {
      "type": "remote",
      "url": "https://mcp.example.com",
      "oauth": {
        "clientId": "...",
        "scopes": ["read", "write"]
      }
    }
  }
}
```

**Features:**
- HTTP/SSE transport with OAuth 2.0 authentication
- Dynamic client registration (RFC 7591)
- OAuth callback server for browser-based auth
- Tool, prompt, and resource discovery
- Server status management: connect, disconnect, enable/disable
- CLI commands: `opencode mcp list`, `opencode mcp auth`, `opencode mcp connect`

---

## LSP Integration

Pre-configured language servers for enhanced code intelligence:

| Language | Server | Features |
|----------|--------|----------|
| TypeScript/JavaScript | typescript-language-server | Full support |
| Deno | deno lsp | Native support |
| Python | pyright | Full support |
| Go | gopls | Full support |
| Rust | rust-analyzer | Full support |
| Zig | zls | Full support |
| C/C++ | clangd | Full support |
| Java | jdtls | Full support |
| Kotlin | kotlin-language-server | Full support |
| Ruby | solargraph | Full support |
| PHP | intelephense | Full support |
| Elixir | elixir-ls | Full support |
| Terraform | terraform-ls | Full support |
| Svelte/Vue/Astro | language-tools | Full support |

**Capabilities:**
- Diagnostics (errors, warnings)
- Hover information
- Go-to-definition
- Find references
- Symbol search

**Configuration:**
```json
{
  "lsp": {
    "typescript": { "disabled": false },
    "custom-lsp": { 
      "command": ["lsp-server", "--stdio"],
      "extensions": [".xyz"]
    }
  }
}
```

---

## Plugin System

Extend O-Code with custom functionality:

**Plugin Structure:**
```typescript
import { Plugin, tool } from "@opencode-ai/plugin"

export const MyPlugin: Plugin = async ({ client, $, directory }) => ({
  // Custom tools
  tool: {
    deploy: tool({
      description: "Deploy the application",
      args: { env: tool.schema.enum(["dev", "prod"]) },
      async execute(args, ctx) {
        return await $`./deploy.sh ${args.env}`.text()
      }
    })
  },
  
  // Event handlers
  async event({ event }) { /* ... */ },
  
  // Modify LLM parameters
  async "chat.params"(input, output) { /* ... */ },
  
  // Permission handling
  async "permission.ask"(input, output) { /* ... */ },
  
  // Custom authentication
  auth: {
    provider: "my-provider",
    methods: [{ type: "api", label: "API Key", /* ... */ }]
  }
})
```

**Available Hooks:**
| Hook | Description |
|------|-------------|
| `event` | Handle any SSE event |
| `config` | Modify configuration on load |
| `tool` | Register custom tools |
| `auth` | Custom authentication methods |
| `chat.message` | New user message received |
| `chat.params` | Modify LLM parameters |
| `permission.ask` | Intercept permission requests |
| `tool.execute.before` | Modify tool arguments |
| `tool.execute.after` | Modify tool output |
| `experimental.chat.messages.transform` | Transform chat history |
| `experimental.chat.system.transform` | Transform system prompt |

**Built-in Plugins:**
- `opencode-copilot-auth` - GitHub Copilot authentication
- `opencode-anthropic-auth` - Anthropic authentication

**Custom Tools:**
Define tools in `.opencode/tool/*.ts` files for automatic loading.

---

## Interfaces

### Terminal UI (TUI)

Built with SolidJS + OpenTUI framework:

**Features:**
- Full-featured chat interface
- Session management (list, create, fork, rename)
- Model and agent selection dialogs
- Command palette (`Ctrl+P`)
- Keybinding customization
- Theme support (multiple built-in themes)
- Toast notifications
- Real-time permission prompts
- Timeline view for session history
- Code block rendering with diff views
- Vim-style keybindings support

**Key Bindings:**
```json
{
  "keybinds": {
    "leader": "ctrl+x",
    "session_new": "<leader>n",
    "session_list": "<leader>l",
    "model_select": "<leader>m"
  }
}
```

### CLI Commands

| Command | Description |
|---------|-------------|
| `opencode` | Launch TUI (default) |
| `opencode run [message]` | Run with a message in headless mode |
| `opencode serve` | Start the API server without TUI |
| `opencode web` | Start server and open web interface |
| `opencode acp` | Start ACP server for Zed editor |
| `opencode mcp` | MCP server management |
| `opencode auth` | Manage provider authentication |
| `opencode agent` | Agent management (create, list) |
| `opencode models` | List available models |
| `opencode stats` | View usage statistics |
| `opencode export` | Export session data |
| `opencode import` | Import session data |
| `opencode github` | GitHub integration commands |
| `opencode pr` | PR-related commands |
| `opencode session` | Session management |
| `opencode steering` | Manage steering files |
| `opencode generate` | Generate agent configurations |
| `opencode upgrade` | Upgrade to latest version |
| `opencode uninstall` | Uninstall O-Code |
| `opencode debug` | Debugging utilities |
| `opencode completion` | Generate shell completion |

### Desktop Application

Native Tauri-based desktop app wrapping the web UI:

**Platform Support:**
| Platform | Format |
|----------|--------|
| macOS (Apple Silicon) | `.dmg`, `.app` |
| macOS (Intel) | `.dmg`, `.app` |
| Windows | NSIS installer (`.exe`) |
| Linux | `.deb`, `.rpm`, AppImage |

**Features:**
- Native file dialogs
- System notifications
- Auto-updates with signature verification
- Persistent window state
- Native menu bar (macOS)
- Bundled O-Code server as sidecar
- Log collection for diagnostics

**Installation:**
```bash
# macOS (Homebrew)
brew install --cask opencode-desktop

# Or download from releases page
```

### Web Application

SolidJS-based web interface (`packages/app`):

**Features:**
- Session management
- Terminal integration (ghostty-web)
- File browser tree
- Model and provider dialogs
- Real-time sync via WebSocket
- Mobile-responsive design
- Theme support

**Running locally:**
```bash
bun run --cwd packages/app dev
```

---

## Integrations

### VS Code Extension

**Installation:** Search "opencode" in VS Code extensions

**Commands:**
| Command | Keybinding | Description |
|---------|------------|-------------|
| Open O-Code | `Cmd+Esc` / `Ctrl+Esc` | Open or focus O-Code terminal |
| New O-Code Terminal | `Cmd+Shift+Esc` | Always open new terminal |
| Add File to Prompt | `Cmd+Alt+K` / `Ctrl+Alt+K` | Insert file reference |

**File Reference Format:**
- Basic: `@path/to/file.ts`
- Single line: `@path/to/file.ts#L37`
- Line range: `@path/to/file.ts#L37-42`

### GitHub Action & Bot

**GitHub Action:**
```yaml
- uses: anomalyco/opencode@v1
  with:
    model: "anthropic/claude-sonnet-4-20250514"
    agent: "build"
    prompt: "Fix the failing tests"
    share: "true"
```

**Bot Mentions:**
- Mention `@opencode` in issues or PRs
- Creates sessions per thread
- Generates PRs from bot changes
- Real-time streaming responses

### Slack Bot

Create AI-powered conversations in Slack:

- Sessions created per thread
- Tool execution with status updates
- Streaming responses to Slack
- Configure with `SLACK_BOT_TOKEN` and `SLACK_APP_TOKEN`

### Zed Editor (ACP)

Agent Client Protocol integration for Zed:

```bash
opencode acp
```

**Features:**
- Bi-directional communication with Zed
- Tool execution from editor
- Real-time updates

---

## SDK & API

### JavaScript/TypeScript SDK

```typescript
import { createOpencode, createOpencodeClient } from "@opencode-ai/sdk"

// Full setup (spawn server + client)
const { client, server } = await createOpencode({ port: 4096 })

// Or connect to existing server
const client = createOpencodeClient({ baseUrl: "http://localhost:4096" })

// Create a session
const session = await client.session.create()

// Send a prompt
await client.session.prompt({
  path: { id: session.data.id },
  body: {
    parts: [
      { type: "file", mime: "text/plain", url: "file://src/index.ts" },
      { type: "text", text: "Write tests for this file" }
    ]
  }
})
```

**Available Namespaces:**
- `client.session.*` - Session management and chat
- `client.project.*` - Project management
- `client.config.*` - Configuration
- `client.provider.*` - AI provider management
- `client.mcp.*` - MCP server management
- `client.lsp.*` - LSP status
- `client.file.*` - File operations
- `client.find.*` - Search operations
- `client.tui.*` - TUI control
- `client.auth.*` - Authentication

### REST API

The O-Code server exposes a full REST API with OpenAPI documentation:

- **Base URL:** `http://localhost:4096`
- **OpenAPI Spec:** `/doc` endpoint
- **SSE Events:** Real-time event streaming

---

## Enterprise & Cloud

### Zen Mode

O-Code's managed cloud service:

**Features:**
- No API keys required
- Load-balanced provider routing
- Usage tracking and billing
- Credit-based pricing
- Team workspace management

**Accessing:**
```bash
opencode auth zen
```

### Console Dashboard

Admin dashboard for Zen Mode (`console.ocode.ai`):

**Features:**
- Workspace management
- Team/member management with roles
- API key generation and management
- Usage analytics with graphs
- Billing (Stripe integration)
  - Credit system with auto-reload
  - Payment history
  - Monthly limits
- Model and provider configuration
- Session sharing viewer

---

## Configuration

### Configuration File

Create `opencode.json` or `opencode.jsonc` in your project root:

```json
{
  "$schema": "https://ocode.ai/config.json",
  
  "model": "anthropic/claude-sonnet-4-20250514",
  "small_model": "anthropic/claude-haiku-4-5",
  "default_agent": "build",
  "theme": "dracula",
  "share": "auto",
  "autoupdate": true,
  "username": "developer",
  
  "provider": {
    "anthropic": {
      "options": { "apiKey": "${ANTHROPIC_API_KEY}" },
      "whitelist": ["claude-*"],
      "blacklist": ["claude-2*"]
    }
  },
  
  "agent": {
    "build": {
      "model": "anthropic/claude-sonnet-4-20250514",
      "temperature": 0.7,
      "steps": 100
    }
  },
  
  "permission": {
    "bash": "ask",
    "edit": { "*": "allow", "*.env": "deny" }
  },
  
  "mcp": {
    "my-server": {
      "type": "local",
      "command": ["node", "server.js"]
    }
  },
  
  "lsp": {
    "typescript": { "disabled": false }
  },
  
  "command": {
    "fix": {
      "template": "Fix this: $ARGS",
      "agent": "build"
    }
  },
  
  "keybinds": {
    "leader": "ctrl+x"
  },
  
  "tui": {
    "scroll_speed": 1.5,
    "diff_style": "auto"
  },
  
  "server": {
    "port": 4096,
    "hostname": "127.0.0.1",
    "mdns": true
  },
  
  "experimental": {
    "batch_tool": true,
    "openTelemetry": true
  }
}
```

### Environment Variables

| Variable | Description |
|----------|-------------|
| `ANTHROPIC_API_KEY` | Anthropic API key |
| `OPENAI_API_KEY` | OpenAI API key |
| `GOOGLE_API_KEY` | Google AI API key |
| `OCODE_INSTALL_DIR` | Custom installation directory |
| `XDG_BIN_DIR` | XDG-compliant bin directory |
| `OPENCODE_CALLER` | Client identifier (e.g., "vscode") |

---

## Additional Resources

- **Documentation:** [ocode.ai/docs](https://ocode.ai/docs)
- **Discord Community:** [discord.gg/ocode](https://discord.gg/ocode)
- **GitHub:** [github.com/anomalyco/opencode](https://github.com/anomalyco/opencode)
- **npm Package:** [@opencode-ai/sdk](https://www.npmjs.com/package/@opencode-ai/sdk)

---

*Last updated: January 2026*