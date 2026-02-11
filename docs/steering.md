# Steering

Steering is a system for providing persistent project knowledge to OpenCode through markdown files. It enables consistent AI behavior across sessions without repeating conventions, preferences, and project context.

## Overview

Steering files are markdown documents that contain project-specific knowledge, conventions, and context that OpenCode should be aware of during every session. Unlike chat messages that are ephemeral, steering files persist and are automatically loaded into the system prompt.

## Directory Structure

Steering files can exist in two locations:

### Global Scope
```
~/.opencode/steering/
├── product.md      # Your default product context
├── tech.md         # Your preferred tech stack
├── structure.md    # Your project structure conventions
└── custom.md       # Any custom steering files
```

### Workspace Scope
```
{workspace}/.opencode/steering/
├── product.md      # Project-specific product context
├── tech.md         # Project-specific tech stack
├── structure.md    # Project-specific structure
└── features/
    └── auth.md     # Feature-specific steering
```

## Scope Precedence

When the same file exists in both global and workspace scopes, **workspace files take precedence**. This allows you to:

1. Define global defaults in `~/.opencode/steering/`
2. Override them per-project in `.opencode/steering/`

For example, if both `~/.opencode/steering/tech.md` and `.opencode/steering/tech.md` exist, only the workspace version will be used.

## Foundational Files

Three files are considered "foundational" and are given priority in the context:

| File | Purpose |
|------|---------||
| `product.md` | Product vision, goals, user personas, and business context |
| `tech.md` | Technology stack, frameworks, libraries, and technical decisions |
| `structure.md` | Project structure, directory layout, and code organization |

These files are loaded first and sorted before custom steering files.

## File References

Steering files can reference other files in your workspace using the `#[[file:path]]` syntax:

```markdown
# Tech Stack

Our package configuration:
#[[file:package.json]]

Our TypeScript configuration:
#[[file:tsconfig.json]]
```

When loaded, these references are resolved and the file contents are inlined:

```markdown
# Tech Stack

Our package configuration:
<referenced-file path="package.json">
{
  "name": "my-project",
  "version": "1.0.0"
}
</referenced-file>
```

### Reference Rules

- Paths are relative to the workspace root
- Absolute paths are supported but must be within the workspace
- References to files outside the workspace are blocked for security
- Missing files result in an error message in the output
- Circular references are detected and prevented

## AGENTS.md Support

OpenCode also recognizes `AGENTS.md` at the workspace root as a steering file. This file is commonly used to provide agent-specific instructions and is automatically discovered.

```
{workspace}/
├── AGENTS.md           # Automatically discovered
└── .opencode/
    └── steering/
        └── ...
```

## CLI Commands

### List Steering Files

```bash
opencode steering list
```

Lists all discovered steering files with their scope and type:

```
Steering files:

  product.md (workspace, foundational)
  tech.md (workspace, foundational)
  structure.md (global, foundational)
  custom.md (workspace)
  features/auth.md (workspace)
```

### Show File Content

```bash
opencode steering show <file>
```

Displays the content of a specific steering file:

```bash
opencode steering show product.md
opencode steering show features/auth.md
```

### Initialize Steering

```bash
opencode steering init [--global]
```

Creates the steering directory with template foundational files:

```bash
# Initialize in current workspace
opencode steering init

# Initialize global steering
opencode steering init --global
```

This creates `product.md`, `tech.md`, and `structure.md` with helpful templates.

### Validate Steering Files

```bash
opencode steering validate
```

Validates all steering files and reports issues:

```
Validation Results:

✓ All steering files are valid

Warnings:
  - large-file.md: File exceeds size limit (1.5MB > 1MB)

Errors:
  - tech.md: File not found: missing-config.json
```

## Best Practices

### 1. Start with Foundational Files

Begin by creating the three foundational files:

```bash
opencode steering init
```

Then customize them for your project.

### 2. Keep Files Focused

Each steering file should have a clear purpose. Instead of one large file, create multiple focused files:

```
.opencode/steering/
├── product.md          # What we're building
├── tech.md             # How we're building it
├── structure.md        # Where things go
├── conventions.md      # Coding conventions
├── testing.md          # Testing approach
└── features/
    ├── auth.md         # Auth feature context
    └── payments.md     # Payments feature context
```

### 3. Use File References Sparingly

While file references are powerful, they increase context size. Reference only essential configuration files.

### 4. Keep Files Under 1MB

Large steering files are truncated. Keep files concise and focused.

### 5. Use Global for Personal Preferences

Put your personal coding preferences and conventions in global steering files:

```
~/.opencode/steering/
├── conventions.md      # Your coding style preferences
├── tools.md            # Your preferred tools and utilities
└── workflows.md        # Your development workflows
```

### 6. Use Workspace for Project-Specific Context

Put project-specific information in workspace steering files:

```
.opencode/steering/
├── product.md          # This project's product context
├── tech.md             # This project's tech stack
└── api.md              # This project's API conventions
```

## Example Files

### product.md

```markdown
# Product Overview

## Vision
We're building a modern task management application that helps teams
collaborate effectively.

## Target Users
- Small to medium development teams
- Remote-first organizations
- Agile practitioners

## Key Features
1. Real-time collaboration
2. Kanban and list views
3. GitHub integration
4. Time tracking

## Success Metrics
- User engagement (daily active users)
- Task completion rate
- Team collaboration frequency
```

### tech.md

```markdown
# Technical Stack

## Frontend
- Next.js 14 with App Router
- TypeScript (strict mode)
- Tailwind CSS + shadcn/ui
- Zustand for state management

## Backend
- Node.js with Hono
- PostgreSQL with Drizzle ORM
- Redis for caching

## Infrastructure
- Vercel for frontend
- Railway for backend
- Cloudflare for CDN

## Package Manager
Bun (not npm or yarn)

## Code Style
- Use ES modules (import/export)
- Prefer async/await over promises
- Use Zod for runtime validation
```

### structure.md

```markdown
# Project Structure

## Directory Layout
#[[file:package.json]]

## Key Directories

### `/src/app`
Next.js App Router pages and layouts.

### `/src/components`
Reusable React components organized by feature.

### `/src/lib`
Shared utilities, hooks, and helpers.

### `/src/server`
Backend API routes and services.

## Naming Conventions
- Components: PascalCase (`UserProfile.tsx`)
- Utilities: camelCase (`formatDate.ts`)
- Constants: SCREAMING_SNAKE_CASE
- Files: kebab-case for non-components
```

## Troubleshooting

### Steering files not loading

1. Check file location: Files must be in `.opencode/steering/` or `~/.opencode/steering/`
2. Check file extension: Only `.md` files are discovered
3. Run `opencode steering list` to see what's discovered

### File references not resolving

1. Check the path is relative to workspace root
2. Ensure the referenced file exists
3. Run `opencode steering validate` to see errors

### Context too large

1. Keep individual files under 1MB
2. Remove unnecessary file references
3. Split large files into smaller, focused files
