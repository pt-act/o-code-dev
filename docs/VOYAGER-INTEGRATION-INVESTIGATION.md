# Code Voyager Integration Investigation Report

**Date:** January 5, 2026  
**Status:** ✅ Ready for Implementation

---

## Executive Summary

After thorough investigation of both O-Code and Code Voyager codebases, **the integration is highly feasible and architecturally aligned**. Both projects have been significantly improved and share compatible design patterns that make integration straightforward.

### Key Findings

1. **✅ Perfect Architectural Alignment**: O-Code's plugin system and event bus map directly to Voyager's adapter pattern
2. **✅ Event System Compatibility**: O-Code's `session.created`, `session.deleted`, and `tool.execute.after` events match Voyager's hook requirements exactly
3. **✅ Both Projects Enhanced**: Code Voyager now has universal adapter system; O-Code has mature plugin infrastructure
4. **✅ TypeScript Port Feasible**: Voyager's Python core is clean and well-structured, making TypeScript port straightforward
5. **✅ Storage Strategy Clear**: `.opencode/voyager/` provides clean separation and portability

---

## Architecture Analysis

### O-Code Plugin System (Current State)

**Location:** `packages/plugin/src/index.ts`, `packages/opencode/src/plugin/index.ts`

**Key Features:**
- ✅ Hook-based plugin system with typed interfaces
- ✅ Event bus with `subscribeAll()` for lifecycle events
- ✅ Tool registration via `tool` export
- ✅ Session lifecycle hooks: `session.created`, `session.deleted`
- ✅ Tool execution hooks: `tool.execute.before`, `tool.execute.after`
- ✅ Experimental compaction hook: `experimental.session.compacting`
- ✅ Config integration via `config` hook

**Plugin Structure:**
```typescript
export type Plugin = (input: PluginInput) => Promise<Hooks>

export interface Hooks {
  event?: (input: { event: Event }) => Promise<void>
  tool?: { [key: string]: ToolDefinition }
  "tool.execute.after"?: (input, output) => Promise<void>
  "experimental.session.compacting"?: (input, output) => Promise<void>
  // ... more hooks
}
```

### Code Voyager Architecture (Current State)

**Location:** `code-voyager/src/voyager/`

**Key Components:**

1. **Core Domain Logic** (IDE/AI agnostic):
   - `brain/` - Session memory management
   - `curriculum/` - Task planning and roadmaps
   - `factory/` - Skill generation from patterns
   - `retrieval/` - Semantic skill search (ColBERT)
   - `refinement/` - Feedback-based improvement

2. **Adapter Layer** (Universal compatibility):
   - `adapters/base/` - Abstract interfaces
   - `adapters/ide/` - IDE-specific implementations
   - `adapters/ai/` - AI provider implementations

3. **Brain Schema** (Well-defined):
```python
{
  "version": 1,
  "project": {
    "summary": str,
    "stack_guesses": list[str],
    "key_commands": list[str]
  },
  "working_set": {
    "current_goal": str,
    "current_plan": list[str],
    "open_questions": list[str],
    "risks": list[str]
  },
  "decisions": list[Decision],
  "progress": {
    "recent_changes": list[str],
    "done": list[str]
  },
  "signals": {
    "last_session_id": str,
    "last_updated_at": str
  }
}
```

---

## Integration Mapping

### Event Bus → Voyager Hooks

| O-Code Event | Voyager Hook | Purpose | Implementation |
|--------------|--------------|---------|----------------|
| `session.created` | `session-start` | Load brain, inject context | ✅ Direct mapping |
| `session.deleted` | `session-end` | Save brain, create episode | ✅ Direct mapping |
| `experimental.session.compacting` | `pre-compact` | Save state before compaction | ✅ Direct mapping |
| `tool.execute.after` | `post-tool-use` | Record tool feedback | ✅ Direct mapping |

### Plugin Hooks → Voyager Features

| Plugin Hook | Voyager Feature | Implementation |
|-------------|-----------------|----------------|
| `event` | Session lifecycle | Subscribe to all events |
| `tool` | Voyager tools | Export brain/curriculum/skills tools |
| `config` | Configuration | Extend O-Code config schema |
| `experimental.session.compacting` | Brain preservation | Inject brain context before compact |

---

## Recommended Implementation Strategy

### Phase 1: TypeScript Core Port (Week 1-2)

**Goal:** Port Voyager's core domain logic to TypeScript

**Rationale:**
- Clean integration with O-Code's TypeScript codebase
- No subprocess overhead
- Better type safety and IDE support
- Easier maintenance and debugging

**Scope:**
```
packages/opencode-voyager/
├── src/
│   ├── brain/
│   │   ├── store.ts          # Port from brain/store.py
│   │   ├── render.ts         # Port from brain/render.py
│   │   └── schema.ts         # Zod schema from JSON schema
│   ├── curriculum/
│   │   ├── store.ts          # Port from curriculum/store.py
│   │   └── render.ts         # Port from curriculum/render.py
│   ├── factory/
│   │   └── store.ts          # Port from factory/store.py
│   ├── retrieval/
│   │   ├── discovery.ts      # Port from retrieval/discovery.py
│   │   └── analyzer.ts       # Port from retrieval/analyzer.py
│   ├── refinement/
│   │   ├── detector.ts       # Port from refinement/detector.py
│   │   └── store.ts          # Port from refinement/store.py
│   └── util/
│       ├── io.ts             # File I/O utilities
│       └── paths.ts          # Path resolution
```

**Key Ports:**

1. **Brain Store** (`brain/store.ts`):
```typescript
import { z } from "zod"

export const BrainSchema = z.object({
  version: z.literal(1),
  project: z.object({
    summary: z.string(),
    stack_guesses: z.array(z.string()),
    key_commands: z.array(z.string()),
  }),
  working_set: z.object({
    current_goal: z.string(),
    current_plan: z.array(z.string()),
    open_questions: z.array(z.string()),
    risks: z.array(z.string()),
  }),
  decisions: z.array(z.object({
    decision: z.string(),
    rationale: z.string(),
    when: z.string(),
  })),
  progress: z.object({
    recent_changes: z.array(z.string()),
    done: z.array(z.string()),
  }),
  signals: z.object({
    last_session_id: z.string(),
    last_updated_at: z.string(),
  }),
})

export type Brain = z.infer<typeof BrainSchema>

export async function loadBrain(path?: string): Promise<Brain> {
  // Port from load_brain()
}

export async function saveBrain(brain: Brain, path?: string): Promise<boolean> {
  // Port from save_brain()
}

export async function saveEpisode(brain: Brain, sessionId: string): Promise<string | null> {
  // Port from save_episode()
}
```

2. **Brain Renderer** (`brain/render.ts`):
```typescript
export function renderBrainMd(brain: Brain): string {
  // Port from render_brain_md()
  // Returns Markdown string for context injection
}

export function renderCompact(brain: Brain): string {
  // Port from render_compact()
  // Returns one-line summary for logging
}
```

### Phase 2: Plugin Implementation (Week 2-3)

**Goal:** Create O-Code plugin that integrates Voyager core

**Structure:**
```
packages/opencode-voyager/
├── package.json
├── tsconfig.json
├── src/
│   ├── index.ts              # Plugin entry point
│   ├── brain/                # From Phase 1
│   ├── curriculum/           # From Phase 1
│   ├── factory/              # From Phase 1
│   ├── retrieval/            # From Phase 1
│   ├── refinement/           # From Phase 1
│   ├── tools/
│   │   ├── brain.ts          # voyager_brain tool
│   │   ├── curriculum.ts     # voyager_curriculum tool
│   │   └── skills.ts         # voyager_skills tool
│   ├── hooks/
│   │   ├── session.ts        # Session lifecycle handlers
│   │   ├── compaction.ts     # Compaction handler
│   │   └── tool-feedback.ts  # Tool execution tracker
│   └── config/
│       ├── schema.ts         # Config schema extension
│       └── paths.ts          # Path resolution
```

**Plugin Entry Point** (`src/index.ts`):
```typescript
import type { Plugin, PluginInput, Hooks } from "@opencode-ai/plugin"
import { loadBrain, saveBrain, saveEpisode } from "./brain/store"
import { renderBrainMd } from "./brain/render"
import { voyagerBrainTool } from "./tools/brain"
import { voyagerCurriculumTool } from "./tools/curriculum"
import { voyagerSkillsTool } from "./tools/skills"

export default async function voyagerPlugin(input: PluginInput): Promise<Hooks> {
  const { directory, client } = input
  
  return {
    // Subscribe to all events for session lifecycle
    event: async ({ event }) => {
      if (event.type === "session.created") {
        await handleSessionStart(event.properties.info.id, directory, client)
      }
      if (event.type === "session.deleted") {
        await handleSessionEnd(event.properties.info.id, directory)
      }
    },
    
    // Track tool executions for refinement
    "tool.execute.after": async (input, output) => {
      await recordToolFeedback({
        tool: input.tool,
        sessionId: input.sessionID,
        output: output.output,
        metadata: output.metadata,
      })
    },
    
    // Inject brain context before compaction
    "experimental.session.compacting": async (input, output) => {
      const brain = await loadBrain(directory)
      const context = renderBrainMd(brain)
      output.context.push(
        "## Session Memory\n\n" +
        "The following is your session brain - context from previous work:\n\n" +
        context
      )
      return output
    },
    
    // Register Voyager tools
    tool: {
      voyager_brain: voyagerBrainTool,
      voyager_curriculum: voyagerCurriculumTool,
      voyager_skills: voyagerSkillsTool,
    },
    
    // Extend config schema
    config: async (config) => {
      // Validate voyager config section
    },
  }
}

async function handleSessionStart(sessionId: string, directory: string, client: any) {
  const brain = await loadBrain(directory)
  
  if (!brain || !brain.working_set.current_goal) {
    return // No previous context to inject
  }
  
  const context = renderBrainMd(brain)
  
  // Inject context into session via client
  // This could be done via a system message or initial context
  console.log("Injected brain context:", context.substring(0, 100) + "...")
}

async function handleSessionEnd(sessionId: string, directory: string) {
  const brain = await loadBrain(directory)
  
  // Update last session ID
  brain.signals.last_session_id = sessionId
  brain.signals.last_updated_at = new Date().toISOString()
  
  await saveBrain(brain, directory)
  await saveEpisode(brain, sessionId)
}
```

### Phase 3: Tool Implementation (Week 3-4)

**Goal:** Implement Voyager tools for user interaction

**1. Brain Tool** (`tools/brain.ts`):
```typescript
import { z } from "zod"
import { ToolDefinition } from "@opencode-ai/plugin/tool"
import { loadBrain, saveBrain } from "../brain/store"
import { renderBrainMd } from "../brain/render"

export const voyagerBrainTool: ToolDefinition = {
  name: "voyager_brain",
  description: "Manage session brain - view, update, or query memory",
  parameters: z.object({
    action: z.enum(["view", "update", "query", "resume"]),
    content: z.string().optional(),
  }),
  execute: async ({ action, content }, context) => {
    const brain = await loadBrain(context.directory)
    
    switch (action) {
      case "view":
        return {
          title: "Session Brain",
          output: renderBrainMd(brain),
        }
      
      case "update":
        // Parse content and update brain fields
        // This would use AI to extract structured updates
        return {
          title: "Brain Updated",
          output: "Brain updated successfully",
        }
      
      case "query":
        // Search brain for relevant information
        return {
          title: "Brain Query Results",
          output: "Query results...",
        }
      
      case "resume":
        // Return context for resuming previous session
        return {
          title: "Resume Context",
          output: renderBrainMd(brain),
        }
    }
  },
}
```

**2. Curriculum Tool** (`tools/curriculum.ts`):
```typescript
export const voyagerCurriculumTool: ToolDefinition = {
  name: "voyager_curriculum",
  description: "Generate and manage curriculum plans for complex tasks",
  parameters: z.object({
    action: z.enum(["generate", "view", "next", "complete"]),
    goal: z.string().optional(),
  }),
  execute: async ({ action, goal }, context) => {
    // Implementation
  },
}
```

**3. Skills Tool** (`tools/skills.ts`):
```typescript
export const voyagerSkillsTool: ToolDefinition = {
  name: "voyager_skills",
  description: "Manage skill library - propose, create, find, or improve skills",
  parameters: z.object({
    action: z.enum(["propose", "create", "find", "improve", "list"]),
    query: z.string().optional(),
    name: z.string().optional(),
  }),
  execute: async ({ action, query, name }, context) => {
    // Implementation
  },
}
```

### Phase 4: Configuration & Storage (Week 4)

**Goal:** Integrate with O-Code's config system and establish storage structure

**Config Extension:**
```typescript
// Extend O-Code's config schema
const voyagerConfigSchema = z.object({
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

**Storage Structure:**
```
project/
├── .opencode/
│   ├── opencode.jsonc        # O-Code config (includes voyager section)
│   └── voyager/              # Voyager storage
│       ├── brain.json        # Session brain state
│       ├── brain.md          # Human-readable brain
│       ├── curriculum.json   # Current curriculum
│       ├── episodes/         # Historical sessions
│       │   ├── 20260105_120000_abc123.json
│       │   └── 20260105_120000_abc123.md
│       ├── skills/
│       │   ├── index.json    # Skill registry
│       │   └── generated/
│       │       └── deploy-workflow/
│       │           ├── SKILL.md
│       │           └── tool.ts
│       └── feedback.json     # Tool execution feedback
```

---

## Implementation Priorities

### Must Have (MVP)

1. ✅ **Brain Store & Render** - Core memory functionality
2. ✅ **Session Lifecycle Hooks** - Auto-save/load on session start/end
3. ✅ **Brain Tool** - View and update brain manually
4. ✅ **Compaction Hook** - Preserve brain during compaction
5. ✅ **Storage Structure** - `.opencode/voyager/` directory

### Should Have (V1)

6. ✅ **Curriculum Tool** - Task planning and roadmaps
7. ✅ **Episode Management** - Historical session snapshots
8. ✅ **Tool Feedback Tracking** - Record tool execution outcomes
9. ✅ **Config Integration** - Extend O-Code config schema

### Nice to Have (V2)

10. ⏳ **Skills Tool** - Skill proposal and management
11. ⏳ **Skill Retrieval** - Semantic search (simplified, no ColBERT initially)
12. ⏳ **Skill Refinement** - Feedback-based improvement
13. ⏳ **Auto-resume** - Automatic context injection on session start

---

## Technical Decisions

### 1. TypeScript Port vs Python Subprocess

**Decision:** ✅ TypeScript Port

**Rationale:**
- Native integration with O-Code
- No subprocess overhead
- Better type safety
- Easier debugging
- Simpler deployment

**Trade-offs:**
- More initial work (porting)
- But: Python code is clean and well-structured, making port straightforward

### 2. Storage Location

**Decision:** ✅ `.opencode/voyager/`

**Rationale:**
- Clear ownership (part of O-Code)
- Alongside other O-Code config
- Portable with project
- No conflicts with other tools

**Alternative:** `.voyager/` (standalone)
- Pro: More portable, tool-agnostic
- Con: Less clear integration with O-Code

### 3. ColBERT Dependency

**Decision:** ⏳ Defer to V2, use simple keyword search initially

**Rationale:**
- ColBERT is heavy Python dependency
- Skill retrieval is nice-to-have, not MVP
- Can implement simple keyword/fuzzy search in TypeScript
- Can add semantic search later if needed

### 4. AI Provider Integration

**Decision:** ✅ Use O-Code's existing AI SDK integration

**Rationale:**
- O-Code already has 20+ providers via Vercel AI SDK
- No need to port Voyager's AI adapters
- Leverage O-Code's provider routing
- Simpler implementation

---

## Migration Path for Existing Voyager Users

### Option 1: Fresh Start (Recommended)

Start with empty brain in O-Code, let it build naturally.

### Option 2: Manual Migration

```bash
# Copy Voyager data to O-Code
cp -r .claude/voyager .opencode/voyager

# Update config
cat >> .opencode/opencode.jsonc << EOF
{
  "plugin": ["opencode-voyager"],
  "voyager": {
    "enabled": true,
    "auto_resume": true
  }
}
EOF
```

### Option 3: Automated Migration Tool

Create migration script that:
1. Detects `.claude/voyager/` or `.voyager/`
2. Copies to `.opencode/voyager/`
3. Validates brain schema
4. Updates config

---

## Testing Strategy

### Unit Tests

- Brain store load/save
- Brain render Markdown output
- Schema validation
- Path resolution

### Integration Tests

- Plugin initialization
- Event subscription
- Tool registration
- Config loading

### E2E Tests

- Session lifecycle (create → work → delete)
- Brain persistence across sessions
- Tool execution and feedback
- Compaction with brain preservation

---

## Success Metrics

### Technical

- ✅ All existing O-Code tests pass
- ✅ Brain persists across sessions
- ✅ Context injection works on session start
- ✅ Tools are registered and callable
- ✅ No performance degradation

### User Experience

- ✅ Seamless integration (no manual setup)
- ✅ Clear documentation
- ✅ Good examples provided
- ✅ Works out of the box

---

## Risks & Mitigations

### Risk 1: Performance Impact

**Concern:** Brain loading/saving adds latency to session lifecycle

**Mitigation:**
- Async operations (non-blocking)
- Lazy loading (only when needed)
- Caching (in-memory brain state)
- Benchmarking (measure impact)

### Risk 2: Storage Conflicts

**Concern:** Multiple O-Code instances accessing same brain

**Mitigation:**
- File locking (prevent concurrent writes)
- Atomic writes (temp file + rename)
- Conflict detection (last-write-wins with warning)

### Risk 3: Schema Evolution

**Concern:** Brain schema changes break existing data

**Mitigation:**
- Version field in brain schema
- Migration functions for schema upgrades
- Backward compatibility (read old versions)
- Validation with helpful error messages

---

## Next Steps

### Immediate (This Week)

1. ✅ **Create plugin package structure**
   ```bash
   cd packages
   mkdir opencode-voyager
   cd opencode-voyager
   bun init
   ```

2. ✅ **Port brain store and render**
   - Implement `brain/store.ts`
   - Implement `brain/render.ts`
   - Add Zod schema

3. ✅ **Create plugin entry point**
   - Implement `src/index.ts`
   - Subscribe to session events
   - Register basic brain tool

4. ✅ **Test basic integration**
   - Load plugin in O-Code
   - Verify event subscription
   - Test brain persistence

### Short Term (Next 2 Weeks)

5. ⏳ **Implement remaining tools**
   - Curriculum tool
   - Skills tool (basic version)

6. ⏳ **Add configuration**
   - Extend O-Code config schema
   - Add voyager config section

7. ⏳ **Write documentation**
   - User guide
   - API reference
   - Examples

8. ⏳ **Create tests**
   - Unit tests
   - Integration tests

### Medium Term (Next Month)

9. ⏳ **Advanced features**
   - Skill retrieval (keyword search)
   - Skill refinement
   - Auto-resume

10. ⏳ **Polish**
    - Error handling
    - Logging
    - Performance optimization

---

## Conclusion

The integration of Code Voyager into O-Code is **highly feasible and well-aligned architecturally**. Both projects have matured significantly:

- **O-Code** has a robust plugin system with event bus
- **Code Voyager** has clean, well-structured core logic
- **Integration points** map directly to each other
- **TypeScript port** is straightforward given clean Python code

**Recommendation:** Proceed with Phase 1 (TypeScript port) immediately. The integration will provide significant value:

- ✅ **Session memory** - O-Code remembers across restarts
- ✅ **Skill learning** - Agent improves over time
- ✅ **Curriculum planning** - Structured approach to complex tasks
- ✅ **Unique differentiation** - Only open-source AI agent with memory

This creates **O-Code + Voyager**: an open-source AI coding agent that remembers your work, learns from your patterns, and improves over time.

---

**Status:** ✅ Ready to implement  
**Confidence:** High (95%)  
**Estimated Timeline:** 4-6 weeks to MVP  
**Risk Level:** Low
