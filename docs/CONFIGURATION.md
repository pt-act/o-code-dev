# O-Code Configuration Reference

> Complete reference for all O-Code configuration options.

---

## Table of Contents

- [Configuration Files](#configuration-files)
- [Schema Reference](#schema-reference)
- [Core Settings](#core-settings)
- [Provider Configuration](#provider-configuration)
- [Agent Configuration](#agent-configuration)
- [Permission Configuration](#permission-configuration)
- [MCP Configuration](#mcp-configuration)
- [LSP Configuration](#lsp-configuration)
- [Command Configuration](#command-configuration)
- [Keybind Configuration](#keybind-configuration)
- [TUI Configuration](#tui-configuration)
- [Server Configuration](#server-configuration)
- [Experimental Features](#experimental-features)
- [Environment Variables](#environment-variables)

---

## Configuration Files

O-Code looks for configuration in the following locations (in order of precedence):

1. **Project config:** `./opencode.json` or `./opencode.jsonc`
2. **Global config:** `~/.config/opencode/config.json`
3. **Environment variables**

### File Format

```json
{
  "$schema": "https://ocode.ai/config.json",
  // Configuration options...
}
```

The `$schema` property enables IDE autocompletion and validation.

---

## Schema Reference

The complete JSON schema is available at:
- **URL:** `https://ocode.ai/config.json`
- **Local:** Run `opencode config schema` to view

---

## Core Settings

### model

The default AI model to use.

```json
{
  "model": "anthropic/claude-sonnet-4-20250514"
}
```

**Format:** `provider/model-name`

**Common values:**
- `anthropic/claude-sonnet-4-20250514`
- `anthropic/claude-haiku-4-5`
- `openai/gpt-4o`
- `google/gemini-2.0-flash`

### small_model

Model used for lightweight tasks (titles, summaries).

```json
{
  "small_model": "anthropic/claude-haiku-4-5"
}
```

### default_agent

The agent to use by default when starting a session.

```json
{
  "default_agent": "build"
}
```

**Values:** `build`, `plan`, or custom agent name

### theme

TUI color theme.

```json
{
  "theme": "dracula"
}
```

**Built-in themes:**
- `default`
- `dracula`
- `tokyo-night`
- `catppuccin`
- `gruvbox`
- `nord`
- `solarized`
- `one-dark`

### share

Session sharing behavior.

```json
{
  "share": "auto"
}
```

| Value | Description |
|-------|-------------|
| `auto` | Automatically share sessions |
| `manual` | Only share when explicitly requested |
| `disabled` | Disable sharing entirely |

### autoupdate

Automatic update behavior.

```json
{
  "autoupdate": true
}
```

| Value | Description |
|-------|-------------|
| `true` | Automatically install updates |
| `false` | Never auto-update |
| `"notify"` | Notify but don't install |

### username

Custom username for display.

```json
{
  "username": "developer"
}
```

---

## Provider Configuration

Configure AI providers under the `provider` key.

### Basic Configuration

```json
{
  "provider": {
    "anthropic": {
      "options": {
        "apiKey": "${ANTHROPIC_API_KEY}"
      }
    }
  }
}
```

### Full Configuration

```json
{
  "provider": {
    "anthropic": {
      "options": {
        "apiKey": "sk-ant-...",
        "baseUrl": "https://api.anthropic.com"
      },
      "whitelist": ["claude-sonnet-*", "claude-haiku-*"],
      "blacklist": ["claude-2*"],
      "disabled": false
    }
  }
}
```

### Provider Options

| Option | Description |
|--------|-------------|
| `options.apiKey` | API key for the provider |
| `options.baseUrl` | Custom API endpoint |
| `whitelist` | Glob patterns for allowed models |
| `blacklist` | Glob patterns for blocked models |
| `disabled` | Disable this provider |

### Supported Providers

```json
{
  "provider": {
    "anthropic": { /* Claude models */ },
    "openai": { /* GPT models */ },
    "google": { /* Gemini models */ },
    "azure": { /* Azure OpenAI */ },
    "bedrock": { /* AWS Bedrock */ },
    "vertex": { /* Google Vertex AI */ },
    "github": { /* GitHub Copilot */ },
    "openrouter": { /* OpenRouter */ },
    "groq": { /* Groq */ },
    "mistral": { /* Mistral */ },
    "xai": { /* xAI/Grok */ },
    "cerebras": { /* Cerebras */ },
    "cohere": { /* Cohere */ },
    "deepinfra": { /* DeepInfra */ },
    "together": { /* TogetherAI */ },
    "perplexity": { /* Perplexity */ },
    "vercel": { /* Vercel AI */ },
    "custom": {
      "type": "openai-compatible",
      "options": {
        "baseUrl": "http://localhost:11434/v1",
        "apiKey": "ollama"
      }
    }
  }
}
```

### Environment Variable Substitution

Use `${VAR_NAME}` for environment variable substitution:

```json
{
  "provider": {
    "anthropic": {
      "options": {
        "apiKey": "${ANTHROPIC_API_KEY}"
      }
    }
  }
}
```

---

## Agent Configuration

Configure agents under the `agent` key.

### Override Built-in Agents

```json
{
  "agent": {
    "build": {
      "model": "anthropic/claude-sonnet-4-20250514",
      "temperature": 0.7,
      "steps": 100
    },
    "plan": {
      "model": "openai/gpt-4o",
      "steps": 50
    }
  }
}
```

### Agent Options

| Option | Description | Default |
|--------|-------------|---------|
| `model` | Override the default model | Global `model` |
| `temperature` | Sampling temperature (0-1) | `0.7` |
| `steps` | Maximum tool execution steps | `100` |
| `prompt` | Additional system prompt | None |
| `mode` | `primary` or `subagent` | Agent default |

### Custom Agents

Define custom agents in config:

```json
{
  "agent": {
    "reviewer": {
      "prompt": "You are a code reviewer. Focus on code quality, security, and best practices.",
      "model": "anthropic/claude-sonnet-4-20250514",
      "mode": "primary"
    }
  }
}
```

Or via markdown files in `.opencode/agent/`:

```markdown
---
name: reviewer
mode: primary
model: anthropic/claude-sonnet-4-20250514
---

You are a code reviewer. Focus on:
- Code quality
- Security vulnerabilities
- Best practices
- Performance issues
```

---

## Permission Configuration

Control tool permissions under the `permission` key.

### Simple Configuration

```json
{
  "permission": {
    "bash": "ask",
    "edit": "allow",
    "read": "allow",
    "write": "ask"
  }
}
```

### Per-Pattern Configuration

```json
{
  "permission": {
    "edit": {
      "*": "allow",
      "*.env": "deny",
      "*.secret": "deny",
      ".git/*": "deny"
    },
    "read": {
      "*": "allow",
      "node_modules/**": "deny"
    }
  }
}
```

### Permission Values

| Value | Description |
|-------|-------------|
| `allow` | Automatically approve |
| `deny` | Automatically reject |
| `ask` | Prompt for each request |

### Doom Loop Prevention

```json
{
  "permission": {
    "doom_loop": "ask"
  }
}
```

Detects and handles repeated failed attempts.

### Per-Agent Permissions

```json
{
  "agent": {
    "plan": {
      "permission": {
        "edit": "deny",
        "bash": "ask"
      }
    }
  }
}
```

---

## MCP Configuration

Configure MCP (Model Context Protocol) servers under the `mcp` key.

### Local MCP Server

```json
{
  "mcp": {
    "filesystem": {
      "type": "local",
      "command": ["npx", "@modelcontextprotocol/server-filesystem"],
      "args": ["/path/to/allowed/directory"],
      "env": {
        "DEBUG": "true"
      }
    }
  }
}
```

### Remote MCP Server

```json
{
  "mcp": {
    "remote-server": {
      "type": "remote",
      "url": "https://mcp.example.com/sse",
      "oauth": {
        "clientId": "your-client-id",
        "scopes": ["read", "write"]
      }
    }
  }
}
```

### MCP Server Options

| Option | Description |
|--------|-------------|
| `type` | `local` or `remote` |
| `command` | Command array for local servers |
| `args` | Additional arguments |
| `env` | Environment variables |
| `url` | URL for remote servers |
| `oauth` | OAuth configuration for remote |
| `disabled` | Disable this server |

---

## LSP Configuration

Configure Language Server Protocol integration under the `lsp` key.

### Disable Built-in LSP

```json
{
  "lsp": {
    "typescript": {
      "disabled": true
    }
  }
}
```

### Custom LSP Server

```json
{
  "lsp": {
    "my-language": {
      "command": ["my-language-server", "--stdio"],
      "extensions": [".mylang", ".ml"],
      "disabled": false
    }
  }
}
```

### Built-in LSP Servers

| Language | Server |
|----------|--------|
| TypeScript/JavaScript | typescript-language-server |
| Python | pyright |
| Go | gopls |
| Rust | rust-analyzer |
| C/C++ | clangd |
| Java | jdtls |
| Ruby | solargraph |
| PHP | intelephense |

---

## Command Configuration

Define custom slash commands under the `command` key.

### Basic Command

```json
{
  "command": {
    "fix": {
      "template": "Fix this issue: $ARGS"
    }
  }
}
```

### Command with Agent

```json
{
  "command": {
    "review": {
      "template": "Review this code for security issues:\n\n$ARGS",
      "agent": "plan"
    }
  }
}
```

### Command Options

| Option | Description |
|--------|-------------|
| `template` | Prompt template with `$ARGS` placeholder |
| `agent` | Use specific agent |
| `model` | Override model |

### Using Commands

In the TUI, type:
```
/fix the failing test in user.ts
```

---

## Keybind Configuration

Customize keyboard shortcuts under the `keybinds` key.

### Leader Key

```json
{
  "keybinds": {
    "leader": "ctrl+x"
  }
}
```

### Custom Bindings

```json
{
  "keybinds": {
    "leader": "ctrl+x",
    "session_new": "<leader>n",
    "session_list": "<leader>l",
    "model_select": "<leader>m",
    "agent_select": "<leader>a",
    "theme_select": "<leader>t",
    "help": "<leader>h",
    "quit": "<leader>q"
  }
}
```

### Key Format

- Modifiers: `ctrl`, `alt`, `shift`, `meta`
- Special keys: `enter`, `tab`, `escape`, `space`, `backspace`
- Function keys: `f1` through `f12`
- Arrow keys: `up`, `down`, `left`, `right`

Examples:
- `ctrl+x`
- `alt+shift+p`
- `<leader>n` (uses configured leader key)

---

## TUI Configuration

Configure Terminal UI settings under the `tui` key.

```json
{
  "tui": {
    "scroll_speed": 1.5,
    "diff_style": "auto"
  }
}
```

### TUI Options

| Option | Description | Default |
|--------|-------------|---------|
| `scroll_speed` | Mouse scroll multiplier | `1.0` |
| `diff_style` | Diff display style | `auto` |

### Diff Styles

| Value | Description |
|-------|-------------|
| `auto` | Automatic based on content |
| `stacked` | Before/after stacked vertically |
| `side-by-side` | Side-by-side comparison |
| `inline` | Inline with additions/deletions |

---

## Server Configuration

Configure the API server under the `server` key.

```json
{
  "server": {
    "port": 4096,
    "hostname": "127.0.0.1",
    "mdns": true,
    "cors": ["https://my-app.com", "http://localhost:3000"]
  }
}
```

### Server Options

| Option | Description | Default |
|--------|-------------|---------|
| `port` | Server port | `4096` |
| `hostname` | Bind address | `127.0.0.1` |
| `mdns` | Enable mDNS discovery | `true` |
| `cors` | Allowed CORS origins | `[]` |

---

## Experimental Features

Enable experimental features under the `experimental` key.

```json
{
  "experimental": {
    "batch_tool": true,
    "openTelemetry": true,
    "hook": {
      "file_edited": {
        "*.ts": [{ "command": ["prettier", "--write"] }],
        "*.py": [{ "command": ["black"] }]
      }
    }
  }
}
```

### Available Experiments

| Feature | Description |
|---------|-------------|
| `batch_tool` | Enable batch tool operations |
| `openTelemetry` | Enable OpenTelemetry tracing |
| `hook` | File edit hooks for formatting |

---

## Environment Variables

O-Code recognizes the following environment variables:

### Provider API Keys

| Variable | Description |
|----------|-------------|
| `ANTHROPIC_API_KEY` | Anthropic API key |
| `OPENAI_API_KEY` | OpenAI API key |
| `GOOGLE_API_KEY` | Google AI API key |
| `AZURE_OPENAI_API_KEY` | Azure OpenAI API key |
| `AWS_ACCESS_KEY_ID` | AWS access key for Bedrock |
| `AWS_SECRET_ACCESS_KEY` | AWS secret key for Bedrock |
| `GITHUB_TOKEN` | GitHub Copilot token |
| `OPENROUTER_API_KEY` | OpenRouter API key |
| `GROQ_API_KEY` | Groq API key |
| `MISTRAL_API_KEY` | Mistral API key |
| `XAI_API_KEY` | xAI API key |

### Installation & Paths

| Variable | Description |
|----------|-------------|
| `OCODE_INSTALL_DIR` | Custom installation directory |
| `XDG_BIN_DIR` | XDG-compliant bin directory |
| `XDG_CONFIG_HOME` | XDG config directory |
| `XDG_DATA_HOME` | XDG data directory |

### Runtime Options

| Variable | Description |
|----------|-------------|
| `OPENCODE_CALLER` | Client identifier (e.g., "vscode") |
| `OPENCODE_DEBUG` | Enable debug logging |
| `OPENCODE_MODEL` | Override default model |
| `OPENCODE_PORT` | Override server port |

### Example .env File

```bash
# API Keys
ANTHROPIC_API_KEY=sk-ant-api03-...
OPENAI_API_KEY=sk-...

# Optional overrides
OPENCODE_MODEL=anthropic/claude-sonnet-4-20250514
OPENCODE_DEBUG=true
```

---

## Complete Example

```json
{
  "$schema": "https://ocode.ai/config.json",
  
  "model": "anthropic/claude-sonnet-4-20250514",
  "small_model": "anthropic/claude-haiku-4-5",
  "default_agent": "build",
  "theme": "dracula",
  "share": "manual",
  "autoupdate": "notify",
  
  "provider": {
    "anthropic": {
      "options": {
        "apiKey": "${ANTHROPIC_API_KEY}"
      }
    },
    "openai": {
      "options": {
        "apiKey": "${OPENAI_API_KEY}"
      },
      "whitelist": ["gpt-4*"]
    }
  },
  
  "agent": {
    "build": {
      "temperature": 0.7,
      "steps": 100
    },
    "reviewer": {
      "prompt": "You are a code reviewer focused on security and best practices.",
      "model": "anthropic/claude-sonnet-4-20250514",
      "mode": "primary"
    }
  },
  
  "permission": {
    "bash": "ask",
    "edit": {
      "*": "allow",
      "*.env": "deny",
      ".git/*": "deny"
    },
    "read": "allow",
    "doom_loop": "ask"
  },
  
  "mcp": {
    "filesystem": {
      "type": "local",
      "command": ["npx", "@modelcontextprotocol/server-filesystem"],
      "args": ["./"]
    }
  },
  
  "lsp": {
    "typescript": { "disabled": false },
    "python": { "disabled": false }
  },
  
  "command": {
    "fix": {
      "template": "Fix this issue: $ARGS",
      "agent": "build"
    },
    "review": {
      "template": "Review this code:\n$ARGS",
      "agent": "reviewer"
    }
  },
  
  "keybinds": {
    "leader": "ctrl+x",
    "session_new": "<leader>n",
    "session_list": "<leader>l"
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
    "hook": {
      "file_edited": {
        "*.ts": [{ "command": ["prettier", "--write"] }]
      }
    }
  }
}
```

---

*Last updated: January 2026*
