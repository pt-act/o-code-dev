# O-Code + Code Voyager Integration Plan

> **Goal**: Integrate Code Voyager's memory and skill capabilities into O-Code, creating an AI coding agent that learns and remembers.

---

## Executive Summary

**Recommendation: Integrate Code Voyager into O-Code**

Both projects are architecturally compatible and share similar design philosophies. The integration would create a unique differentiation for O-Code: an open-source Claude Code alternative **that remembers across sessions and improves over time**.

### Key Benefits

| Benefit | Description |
|---------|-------------|
| **Session Memory** | O-Code remembers context across restarts |
| **Skill Learning** | Agent improves based on usage patterns |
| **Curriculum Planning** | Structured onboarding for new codebases |
| **Provider Flexibility** | 9 AI providers + O-Code's 20+ providers |
| **Universal Editor Support** | Works in TUI, Desktop, Web, VS Code, Emacs, Vim |

---

## Architecture Comparison

### O-Code Architecture

```
┌─────────────────────────────────────────────────────────────────────┐
│                           O-Code                                     │
├─────────────────────────────────────────────────────────────────────┤
│  Clients: TUI | Desktop | Web | VS Code | Slack                      │
│                              │                                       │
│                    REST API + SSE (Hono)                             │
│                              │                                       │
│  ┌─────────┐ ┌─────────┐ ┌─────────┐ ┌─────────┐ ┌─────────┐       │
│  │ Session │ │  Agent  │ │Provider │ │  Tools  │ │  Plugin │       │
│  │ Manager │ │ System  │ │ Router  │ │ Engine  │ │ System  │       │
│  └─────────┘ └─────────┘ └─────────┘ └─────────┘ └─────────┘       │
│                              │                                       │
│  ┌─────────┐ ┌─────────┐ ┌─────────┐                                │
│  │   MCP   │ │   LSP   │ │  Event  │                                │
│  │ Client  │ │ Manager │ │   Bus   │                                │
│  └─────────┘ └─────────┘ └─────────┘                                │
└─────────────────────────────────────────────────────────────────────┘

Language: TypeScript (Bun)
AI SDK: Vercel AI SDK
Providers: 20+ (Claude, GPT, Gemini, Ollama, etc.)
```

### Code Voyager Architecture

```
┌─────────────────────────────────────────────────────────────────────┐
│                        Code Voyager                                  │
├─────────────────────────────────────────────────────────────────────┤
│  CLI Commands: brain | curriculum | factory | skill | feedback      │
│                              │                                       │
│  ┌─────────────────────────────────────────────────────────────┐   │
│  │                    Adapter Layer                              │   │
│  │  ┌─────────────┐              ┌─────────────────┐           │   │
│  │  │ IDE Adapters│              │  AI Providers   │           │   │
│  │  │ • Claude    │              │  • Claude       │           │   │
│  │  │ • Generic   │              │  • OpenAI       │           │   │
│  │  │ • VS Code   │              │  • Gemini       │           │   │
│  │  │ • Emacs     │              │  • Cohere       │           │   │
│  │  │ • Sublime   │              │  • Ollama + 4   │           │   │
│  │  └─────────────┘              └─────────────────┘           │   │
│  └─────────────────────────────────────────────────────────────┘   │
│                              │                                       │
│  ┌─────────────────────────────────────────────────────────────┐   │
│  │                    Core Skills                                │   │
│  │  ┌────────────┐ ┌────────────┐ ┌────────────┐               │   │
│  │  │  Session   │ │ Curriculum │ │   Skill    │               │   │
│  │  │   Brain    │ │  Planner   │ │  Factory   │               │   │
│  │  └────────────┘ └────────────┘ └────────────┘               │   │
│  │  ┌────────────┐ ┌────────────┐                               │   │
│  │  │   Skill    │ │   Skill    │                               │   │
│  │  │ Retrieval  │ │ Refinement │                               │   │
│  │  └────────────┘ └────────────┘                               │   │
│  └─────────────────────────────────────────────────────────────┘   │
│                              │                                       │
│  Storage: .voyager/brain.json | episodes/ | skills/                  │
└─────────────────────────────────────────────────────────────────────┘

Language: Python (uv)
Hook System: stdin/stdout JSON protocol
Providers: 9 (Claude, GPT, Gemini, Cohere, Ollama, etc.)
```

---

## Integration Points Analysis

### Perfect Alignment ✅

| O-Code Feature | Code Voyager Feature | Integration Path |
|----------------|---------------------|------------------|
| **Plugin System** | Voyager Skills | Native plugin with `tool` exports |
| **Event Bus** | Hook System | Subscribe to session lifecycle events |
| **Session Manager** | Session Brain | Persist brain state on session events |
| **Agent System** | 5 Core Skills | Add as new agents or subagents |
| **Tool Registry** | Skill Tools | Register Voyager tools |
| **Config System** | Config TOML | Extend O-Code config schema |
| **Experimental Hooks** | IDE Hooks | Map directly to Voyager hooks |

### O-Code Hooks → Voyager Hooks Mapping

| O-Code Hook | Voyager Hook | Purpose |
|-------------|--------------|---------|
| `session.created` | `session-start` | Load brain, inject context |
| `session.deleted` | `session-end` | Update brain, save state |
| `experimental.session.compacting` | `pre-compact` | Save state before compaction |
| `tool.execute.after` | `post-tool-use` | Record tool outcomes for refinement |

---

## Proposed Integrated Architecture

```
┌─────────────────────────────────────────────────────────────────────────────────┐
│                           O-Code + Voyager                                       │
├─────────────────────────────────────────────────────────────────────────────────┤
│                                                                                  │
│  ┌─────────────────────────────────────────────────────────────────────────┐   │
│  │                           O-Code Core                                     │   │
│  │  ┌────────────────────────────────────────────────────────────────┐     │   │
│  │  │                      Agents                                      │     │   │
│  │  │  ┌────────┐ ┌────────┐ ┌─────────┐ ┌─────────┐ ┌────────────┐ │     │   │
│  │  │  │ build  │ │  plan  │ │ general │ │ explore │ │  voyager*  │ │     │   │
│  │  │  └────────┘ └────────┘ └─────────┘ └─────────┘ └────────────┘ │     │   │
│  │  └────────────────────────────────────────────────────────────────┘     │   │
│  │                                                                          │   │
│  │  ┌─────────┐ ┌─────────┐ ┌─────────┐ ┌─────────┐ ┌─────────────────┐  │   │
│  │  │ Session │ │Provider │ │  Tools  │ │  Plugin │ │  Voyager Plugin* │  │   │
│  │  │ Manager │ │ Router  │ │ Engine  │ │ System  │ │                   │  │   │
│  │  └────┬────┘ └─────────┘ └────┬────┘ └────┬────┘ └────────┬──────────┘  │   │
│  │       │                       │           │                │             │   │
│  │  ┌────┴───────────────────────┴───────────┴────────────────┴──────────┐ │   │
│  │  │                         Event Bus                                    │ │   │
│  │  │  session.created | session.deleted | tool.execute.* | message.*     │ │   │
│  │  └─────────────────────────────────────────────────────────────────────┘ │   │
│  └──────────────────────────────────────────────────────────────────────────┘   │
│                                         │                                        │
│                                         ▼                                        │
│  ┌──────────────────────────────────────────────────────────────────────────┐   │
│  │                    Voyager Integration Layer*                              │   │
│  │                                                                            │   │
│  │  ┌──────────────────┐  ┌──────────────────┐  ┌──────────────────────┐   │   │
│  │  │   Session Brain   │  │ Curriculum Plan  │  │   Skill Factory      │   │   │
│  │  │  ─────────────    │  │  ─────────────   │  │   ─────────────      │   │   │
│  │  │  • Working Memory │  │  • Task Roadmaps │  │  • Pattern Detection │   │   │
│  │  │  • Context Resume │  │  • Onboarding    │  │  • Skill Generation  │   │   │
│  │  │  • Decision Log   │  │  • Refactor Plan │  │  • Workflow Capture  │   │   │
│  │  └──────────────────┘  └──────────────────┘  └──────────────────────┘   │   │
│  │                                                                            │   │
│  │  ┌──────────────────┐  ┌──────────────────┐  ┌──────────────────────┐   │   │
│  │  │  Skill Retrieval  │  │ Skill Refinement │  │   Generated Skills   │   │   │
│  │  │  ─────────────    │  │  ─────────────   │  │   ─────────────      │   │   │
│  │  │  • ColBERT Search │  │  • Feedback Loop │  │  • Custom Commands   │   │   │
│  │  │  • Semantic Match │  │  • Auto-Improve  │  │  • Project-Specific  │   │   │
│  │  └──────────────────┘  └──────────────────┘  └──────────────────────┘   │   │
│  └──────────────────────────────────────────────────────────────────────────┘   │
│                                         │                                        │
│                                         ▼                                        │
│  ┌──────────────────────────────────────────────────────────────────────────┐   │
│  │                         Storage Layer                                      │   │
│  │                                                                            │   │
│  │  .opencode/voyager/                                                        │   │
│  │  ├── brain.json          # Session brain state                             │   │
│  │  ├── brain.md            # Human-readable brain                            │   │
│  │  ├── curriculum.json     # Curriculum plans                                │   │
│  │  ├── episodes/           # Historical session snapshots                    │   │
│  │  ├── skills/             # Generated skills                                │   │
│  │  │   └── generated/                                                        │   │
│  │  ├── skill-index/        # ColBERT embeddings                              │   │
│  │  └── feedback.db         # Tool execution feedback                         │   │
│  └──────────────────────────────────────────────────────────────────────────┘   │
│                                                                                  │
│  * = New components from integration                                             │
└─────────────────────────────────────────────────────────────────────────────────┘
```

---

## Integration Strategy

### Phase 1: Plugin-Based Integration (Recommended First Step)

Create a native O-Code plugin that wraps Voyager's functionality. This requires minimal changes to O-Code core.

```typescript
// packages/opencode-voyager/src/index.ts
import type { Plugin, PluginInput, Hooks } from "@opencode/plugin"
import { spawn } from "bun"

export default async function voyagerPlugin(input: PluginInput): Promise<Hooks> {
  const { directory, client } = input
  
  return {
    // Subscribe to all events for session lifecycle
    event: async (event) => {
      if (event.type === "session.created") {
        await injectBrainContext(event.properties.info.id, client)
      }
      if (event.type === "session.deleted") {
        await updateBrain(event.properties.info.id, directory)
      }
    },
    
    // Track tool executions for skill refinement
    "tool.execute.after": async (ctx) => {
      await recordToolFeedback(ctx.tool, ctx.result, directory)
    },
    
    // Register Voyager tools
    tool: {
      voyager_brain: voyagerBrainTool,
      voyager_curriculum: voyagerCurriculumTool,
      voyager_skills: voyagerSkillsTool,
    },
    
    // Intercept compaction to save state
    "experimental.session.compacting": async (ctx) => {
      await saveStateBeforeCompact(ctx.session, directory)
      return ctx
    }
  }
}
```

#### Implementation Files

```
packages/opencode-voyager/
├── package.json
├── tsconfig.json
├── src/
│   ├── index.ts           # Plugin entry point
│   ├── brain/
│   │   ├── inject.ts      # Brain context injection
│   │   ├── update.ts      # Brain state updates
│   │   └── schema.ts      # Brain JSON schema
│   ├── curriculum/
│   │   ├── planner.ts     # Curriculum generation
│   │   └── templates.ts   # Plan templates
│   ├── skills/
│   │   ├── factory.ts     # Skill proposal/scaffolding
│   │   ├── retrieval.ts   # Semantic skill search
│   │   └── refinement.ts  # Feedback-based improvement
│   ├── tools/
│   │   ├── brain.ts       # voyager_brain tool
│   │   ├── curriculum.ts  # voyager_curriculum tool
│   │   └── skills.ts      # voyager_skills tool
│   └── storage/
│       ├── paths.ts       # Path resolution
│       └── io.ts          # Read/write operations
└── tests/
    └── ...
```

### Phase 2: Native Agent Integration

Add Voyager as a native O-Code agent for deeper integration.

```typescript
// packages/opencode/src/agent/voyager.ts
export const voyagerAgent: Agent.Info = {
  name: "voyager",
  description: "Memory and learning agent - manages session brain, skills, and curriculum",
  mode: "subagent",
  hidden: false,
  color: "#8B5CF6", // Purple for Voyager
  permission: {
    read: "allow",
    write: "allow",
    bash: "ask",
  },
  prompt: `You are Voyager, the memory and learning component of O-Code.

Your capabilities:
1. **Session Brain** - Remember context across sessions
   - Track what the user is working on
   - Remember decisions made
   - Resume where they left off

2. **Curriculum Planning** - Create learning roadmaps
   - Onboard users to new codebases
   - Plan refactoring sequences
   - Structure complex tasks

3. **Skill Factory** - Create reusable skills
   - Detect workflow patterns
   - Propose new skills
   - Scaffold skill implementations

4. **Skill Retrieval** - Find relevant skills
   - Semantic search over skill library
   - Suggest applicable skills

5. **Skill Refinement** - Improve skills
   - Analyze tool feedback
   - Recommend improvements

Use the voyager_* tools to access these capabilities.
`,
  options: {
    brain_auto_save: true,
    skill_indexing: true,
  }
}
```

### Phase 3: Deep Core Integration

For maximum integration, port Voyager's Python core to TypeScript and embed directly.

```typescript
// packages/opencode/src/voyager/
├── brain/
│   ├── index.ts           # Brain manager
│   ├── schema.ts          # Zod schemas
│   └── persistence.ts     # Storage layer
├── curriculum/
│   ├── index.ts           # Curriculum planner
│   └── templates.ts       # Plan templates
├── skills/
│   ├── factory.ts         # Skill factory
│   ├── retrieval.ts       # ColBERT-based search
│   └── refinement.ts      # Feedback processor
├── index.ts               # Main exports
└── config.ts              # Voyager configuration
```

---

## Detailed Implementation Plan

### Step 1: Create Plugin Package (Week 1-2)

```bash
# Create new package
cd packages
mkdir opencode-voyager
cd opencode-voyager

# Initialize
bun init
```

**Tasks:**
- [ ] Set up package structure
- [ ] Implement brain injection on session start
- [ ] Implement brain update on session end
- [ ] Create basic storage layer
- [ ] Add to O-Code plugin registry

### Step 2: Implement Core Tools (Week 2-3)

**voyager_brain Tool:**
```typescript
{
  name: "voyager_brain",
  description: "Manage session brain - view, update, or query memory",
  args: {
    action: z.enum(["view", "update", "query", "resume"]),
    content: z.string().optional(),
  },
  execute: async (args, ctx) => {
    switch (args.action) {
      case "view": return await getBrainState(ctx.project)
      case "update": return await updateBrain(args.content, ctx.project)
      case "query": return await queryBrain(args.content, ctx.project)
      case "resume": return await getResumeContext(ctx.project)
    }
  }
}
```

**voyager_curriculum Tool:**
```typescript
{
  name: "voyager_curriculum",
  description: "Generate and manage curriculum plans",
  args: {
    action: z.enum(["generate", "view", "next"]),
    goal: z.string().optional(),
  },
  execute: async (args, ctx) => {
    // Implementation
  }
}
```

**voyager_skills Tool:**
```typescript
{
  name: "voyager_skills",
  description: "Manage skill library - propose, create, find, or improve skills",
  args: {
    action: z.enum(["propose", "create", "find", "improve", "list"]),
    query: z.string().optional(),
    name: z.string().optional(),
  },
  execute: async (args, ctx) => {
    // Implementation
  }
}
```

### Step 3: Event Bus Integration (Week 3-4)

```typescript
// Subscribe to session lifecycle
Bus.subscribe(Session.Event.Created, async ({ info }) => {
  const brainContext = await loadBrain(info.id)
  if (brainContext) {
    await injectSystemContext(info.id, brainContext)
  }
})

Bus.subscribe(Session.Event.Deleted, async ({ info }) => {
  await saveBrain(info.id)
  await saveEpisode(info.id)
})

// Track tool usage for refinement
Bus.subscribe(Tool.Event.Executed, async ({ tool, result, sessionId }) => {
  await recordToolFeedback({ tool, result, sessionId })
})
```

### Step 4: Configuration Integration (Week 4)

Extend O-Code's config schema:

```typescript
// packages/opencode/src/config/schema.ts
const voyagerConfig = z.object({
  enabled: z.boolean().default(true),
  auto_resume: z.boolean().default(true),
  brain: z.object({
    auto_save: z.boolean().default(true),
    save_interval_minutes: z.number().default(5),
  }),
  skills: z.object({
    auto_propose: z.boolean().default(true),
    index_on_start: z.boolean().default(false),
  }),
  curriculum: z.object({
    auto_generate: z.boolean().default(false),
  }),
  storage_dir: z.string().default(".opencode/voyager"),
})
```

**opencode.json example:**
```json
{
  "voyager": {
    "enabled": true,
    "auto_resume": true,
    "brain": {
      "auto_save": true
    },
    "skills": {
      "auto_propose": true
    }
  }
}
```

### Step 5: Voyager Agent (Week 5)

Create the Voyager agent that users can switch to:

```markdown
<!-- .opencode/agent/voyager.md -->
---
name: voyager
description: Memory and learning agent
mode: primary
color: "#8B5CF6"
---

You are Voyager, the memory and learning component of O-Code.

## Your Purpose

Help the user leverage O-Code's memory capabilities:
- **Remember** what they're working on across sessions
- **Plan** structured approaches to complex tasks
- **Learn** from their workflows and create reusable skills
- **Improve** over time based on feedback

## When to Use Your Skills

1. **Session Start**: Check if there's previous context to resume
2. **Complex Tasks**: Generate a curriculum plan
3. **Repetitive Workflows**: Propose new skills
4. **Finding Help**: Search skill library

## Tools Available

- `voyager_brain` - Manage session memory
- `voyager_curriculum` - Create task plans
- `voyager_skills` - Manage skill library
```

### Step 6: Slash Commands (Week 5-6)

Add convenience commands:

```markdown
<!-- .opencode/command/resume.md -->
---
name: resume
description: Resume previous session context
---

Use the voyager_brain tool with action "resume" to get the previous session context and continue where the user left off.
```

```markdown
<!-- .opencode/command/plan.md -->
---
name: plan
description: Generate a curriculum plan for a goal
args:
  goal: The goal to plan for
---

Use the voyager_curriculum tool to generate a structured plan for achieving: $goal
```

```markdown
<!-- .opencode/command/skills.md -->
---
name: skills
description: Search or manage skills
args:
  query: Search query or action
---

Use the voyager_skills tool to find or manage skills related to: $query
```

---

## Storage Structure

```
project/
├── .opencode/
│   ├── opencode.json        # O-Code config (includes voyager section)
│   ├── agent/
│   │   └── voyager.md       # Voyager agent definition
│   ├── command/
│   │   ├── resume.md
│   │   ├── plan.md
│   │   └── skills.md
│   └── voyager/             # Voyager storage
│       ├── brain.json       # Session brain state
│       ├── brain.md         # Human-readable brain
│       ├── curriculum.json  # Current curriculum
│       ├── curriculum.md
│       ├── episodes/        # Historical sessions
│       │   ├── 2026-01-05_session-abc123.json
│       │   └── ...
│       ├── skills/
│       │   ├── index.json   # Skill registry
│       │   └── generated/
│       │       ├── deploy-workflow/
│       │       │   ├── SKILL.md
│       │       │   └── tool.ts
│       │       └── ...
│       ├── skill-index/     # ColBERT embeddings (optional)
│       └── feedback.db      # SQLite feedback database
```

---

## Brain Schema

```typescript
// packages/opencode-voyager/src/brain/schema.ts
import { z } from "zod"

export const BrainSchema = z.object({
  version: z.literal("1.0"),
  updated_at: z.string().datetime(),
  session_id: z.string().optional(),
  
  project: z.object({
    name: z.string(),
    description: z.string(),
    tech_stack: z.array(z.string()),
    key_files: z.array(z.string()),
  }),
  
  working_set: z.object({
    current_goal: z.string().optional(),
    active_files: z.array(z.string()),
    recent_changes: z.array(z.object({
      file: z.string(),
      summary: z.string(),
      timestamp: z.string(),
    })),
  }),
  
  decisions: z.array(z.object({
    description: z.string(),
    rationale: z.string(),
    timestamp: z.string(),
  })),
  
  progress: z.object({
    completed: z.array(z.string()),
    in_progress: z.array(z.string()),
    blocked: z.array(z.object({
      task: z.string(),
      blocker: z.string(),
    })),
    next_steps: z.array(z.string()),
  }),
  
  context: z.object({
    important_notes: z.array(z.string()),
    patterns_discovered: z.array(z.string()),
    gotchas: z.array(z.string()),
  }),
})

export type Brain = z.infer<typeof BrainSchema>
```

---

## Migration Guide

### For Existing Code Voyager Users

If you have `.claude/voyager/` data:

```bash
# Migrate Voyager data to O-Code
mv .claude/voyager .opencode/voyager

# Update config
cat >> opencode.json << EOF
{
  "voyager": {
    "enabled": true,
    "auto_resume": true
  }
}
EOF
```

### For Existing O-Code Users

No migration needed - Voyager is opt-in via plugin or config.

```json
// opencode.json
{
  "plugin": ["opencode-voyager"],
  "voyager": {
    "enabled": true
  }
}
```

---

## Feature Parity Checklist

| Code Voyager Feature | O-Code Integration | Status |
|---------------------|-------------------|--------|
| Session Brain | Plugin + Event Bus | 🔴 Planned |
| Brain Injection | session.created event | 🔴 Planned |
| Brain Update | session.deleted event | 🔴 Planned |
| Curriculum Planner | voyager_curriculum tool | 🔴 Planned |
| Skill Factory | voyager_skills tool | 🔴 Planned |
| Skill Retrieval | ColBERT integration | 🔴 Planned |
| Skill Refinement | tool.execute.after hook | 🔴 Planned |
| Generic CLI | N/A (native to O-Code) | ✅ Not needed |
| VS Code Extension | Existing O-Code VS Code | ✅ Compatible |
| Emacs/Sublime | Via O-Code server API | 🟡 Future |
| 9 AI Providers | O-Code has 20+ | ✅ Superset |

---

## Open Questions

1. **TypeScript Port vs Python Subprocess?**
   - Option A: Port Voyager core to TypeScript (full integration)
   - Option B: Call Python CLI via subprocess (faster to implement)
   - **Recommendation**: Start with subprocess, port later

2. **Storage Location?**
   - Option A: `.opencode/voyager/` (alongside O-Code config)
   - Option B: `.voyager/` (standalone, portable)
   - **Recommendation**: `.opencode/voyager/` for integration

3. **ColBERT Dependency?**
   - Heavy Python dependency for semantic search
   - Could use simpler embedding approach in TypeScript
   - **Recommendation**: Optional feature, default to keyword search

4. **Skill Format Compatibility?**
   - Voyager uses SKILL.md with YAML frontmatter
   - O-Code uses agent/*.md and command/*.md
   - **Recommendation**: Convert to O-Code format

---

## Conclusion

The integration is highly feasible and would provide significant value. The recommended approach:

1. **Start with Plugin** - Fastest path to working integration
2. **Use Event Bus** - Clean lifecycle management
3. **Maintain Compatibility** - Support existing Voyager data
4. **Iterate** - Add advanced features (ColBERT, auto-skill generation) over time

This creates **O-Code + Voyager**: an open-source AI coding agent that remembers your work, learns from your patterns, and improves over time.

---

*Document created: January 5, 2026*
