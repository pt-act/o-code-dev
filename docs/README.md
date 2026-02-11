# O-Code Documentation

> Central documentation hub for the O-Code AI coding agent.

---

## 📚 Documentation Index

| Document | Description |
|----------|-------------|
| [**FEATURES.md**](./FEATURES.md) | Comprehensive feature documentation covering all O-Code capabilities |
| [**ARCHITECTURE.md**](./ARCHITECTURE.md) | Technical architecture overview and system design |
| [**PACKAGES.md**](./PACKAGES.md) | Complete reference for all packages in the monorepo |
| [**SDK.md**](./SDK.md) | TypeScript SDK usage guide with examples |
| [**CONFIGURATION.md**](./CONFIGURATION.md) | Complete configuration reference |
| [**steering.md**](./steering.md) | Steering file system documentation |

---

## 🚀 Quick Links

### Getting Started
- [Installation Guide](https://ocode.ai/docs)
- [Configuration Reference](./CONFIGURATION.md)
- [CLI Commands](./FEATURES.md#cli-commands)

### For Users
- [Feature Overview](./FEATURES.md)
- [Agent System](./FEATURES.md#agent-system)
- [Built-in Tools](./FEATURES.md#built-in-tools)
- [MCP Integration](./FEATURES.md#mcp-model-context-protocol)
- [Steering Files](./steering.md)

### For Developers
- [Architecture Overview](./ARCHITECTURE.md)
- [SDK Guide](./SDK.md)
- [Package Reference](./PACKAGES.md)
- [Contributing Guide](../CONTRIBUTING.md)
- [Style Guide](../STYLE_GUIDE.md)

### Integrations
- [VS Code Extension](./FEATURES.md#vs-code-extension)
- [GitHub Action](./FEATURES.md#github-action--bot)
- [Slack Bot](./FEATURES.md#slack-bot)
- [Desktop App](./FEATURES.md#desktop-application)

---

## 📖 Documentation Structure

```
docs/
├── README.md          # This index file
├── FEATURES.md        # Complete feature documentation
├── ARCHITECTURE.md    # System architecture
├── PACKAGES.md        # Package reference
├── SDK.md             # SDK usage guide
├── CONFIGURATION.md   # Configuration reference
└── steering.md        # Steering files documentation

Root files:
├── README.md          # Project overview
├── CONTRIBUTING.md    # Contribution guidelines
├── STYLE_GUIDE.md     # Code style guidelines
├── AGENTS.md          # Agent-specific guidelines
└── STATS.md           # Project statistics

specs/
└── project.md         # Multi-project API specification
```

---

## 🔗 External Resources

- **Website:** [ocode.ai](https://ocode.ai)
- **Documentation:** [ocode.ai/docs](https://ocode.ai/docs)
- **Discord:** [discord.gg/ocode](https://discord.gg/ocode)
- **GitHub:** [github.com/anomalyco/opencode](https://github.com/anomalyco/opencode)
- **npm:** [@opencode-ai/sdk](https://www.npmjs.com/package/@opencode-ai/sdk)

---

## 📝 Documentation Conventions

### Markdown Standards
- Use ATX-style headers (`#`, `##`, `###`)
- Include table of contents for documents over 500 lines
- Use code blocks with language identifiers
- Link to related documentation where relevant

### Updating Documentation
1. Edit the relevant `.md` file in `docs/`
2. Update links if file names change
3. Keep this index updated with new documents
4. Test all internal links before committing

### Document Types

| Type | Location | Purpose |
|------|----------|----------|
| User Docs | `docs/` | End-user documentation |
| API Docs | Generated | Auto-generated from OpenAPI |
| Package Docs | `packages/*/README.md` | Package-specific docs |
| Specs | `specs/` | Feature specifications |

---

## 🆘 Need Help?

- **Issues:** [GitHub Issues](https://github.com/anomalyco/opencode/issues)
- **Discussions:** [GitHub Discussions](https://github.com/anomalyco/opencode/discussions)
- **Discord:** [discord.gg/ocode](https://discord.gg/ocode)

---

*Last updated: January 2026*