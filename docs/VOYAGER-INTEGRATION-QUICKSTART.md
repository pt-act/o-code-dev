# Code Voyager Integration - Quick Start Guide

## 🚀 Implementation Checklist

### Phase 1: TypeScript Core Port (Week 1-2)

#### Step 1: Create Package Structure
```bash
cd packages
mkdir opencode-voyager
cd opencode-voyager
bun init
```

#### Step 2: Setup Package Configuration

**package.json:**
```json
{
  "name": "@opencode-ai/voyager",
  "version": "0.1.0",
  "type": "module",
  "exports": {
    ".": "./src/index.ts"
  },
  "dependencies": {
    "@opencode-ai/plugin": "workspace:*",
    "@opencode-ai/sdk": "workspace:*",
    "zod": "catalog:"
  }
}
```

**tsconfig.json:**
```json
{
  "extends": "@tsconfig/bun/tsconfig.json",
  "compilerOptions": {
    "strict": true,
    "esModuleInterop": true
  }
}
```

#### Step 3: Port Brain Store

**src/brain/store.ts:**
```typescript
import { z } from "zod"
import { readFile, writeFile } from "fs/promises"
import { join } from "path"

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

export function createEmptyBrain(sessionId: string = ""): Brain {
  return {
    version: 1,
    project: {
      summary: "",
      stack_guesses: [],
      key_commands: [],
    },
    working_set: {
      current_goal: "",
      current_plan: [],
      open_questions: [],
      risks: [],
    },
    decisions: [],
    progress: {
      recent_changes: [],
      done: [],
    },
    signals: {
      last_session_id: sessionId,
      last_updated_at: new Date().toISOString(),
    },
  }
}

export async function loadBrain(directory: string): Promise<Brain> {
  const path = join(directory, ".opencode", "voyager", "brain.json")
  
  try {
    const content = await readFile(path, "utf-8")
    const data = JSON.parse(content)
    return BrainSchema.parse(data)
  } catch (error) {
    console.log("No brain found or invalid, creating empty brain")
    return createEmptyBrain()
  }
}

export async function saveBrain(brain: Brain, directory: string): Promise<boolean> {
  const path = join(directory, ".opencode", "voyager", "brain.json")
  
  try {
    // Validate before saving
    BrainSchema.parse(brain)
    
    // Ensure directory exists
    const dir = join(directory, ".opencode", "voyager")
    await Bun.write(dir, "") // Create directory
    
    await writeFile(path, JSON.stringify(brain, null, 2))
    return true
  } catch (error) {
    console.error("Failed to save brain:", error)
    return false
  }
}

export async function saveEpisode(
  brain: Brain,
  sessionId: string,
  directory: string
): Promise<string | null> {
  const timestamp = new Date().toISOString().replace(/[:.]/g, "-")
  const filename = `${timestamp}_${sessionId.substring(0, 8)}.json`
  const path = join(directory, ".opencode", "voyager", "episodes", filename)
  
  try {
    await writeFile(path, JSON.stringify(brain, null, 2))
    return path
  } catch (error) {
    console.error("Failed to save episode:", error)
    return null
  }
}
```

#### Step 4: Port Brain Renderer

**src/brain/render.ts:**
```typescript
import type { Brain } from "./store"

export function renderBrainMd(brain: Brain): string {
  const lines: string[] = []
  
  lines.push("# Session Brain")
  lines.push("")
  
  // Project section
  if (brain.project.summary) {
    lines.push(`**Project:** ${brain.project.summary}`)
    lines.push("")
  }
  
  if (brain.project.stack_guesses.length > 0) {
    lines.push(`**Stack:** ${brain.project.stack_guesses.join(", ")}`)
    lines.push("")
  }
  
  if (brain.project.key_commands.length > 0) {
    lines.push("**Commands:**")
    for (const cmd of brain.project.key_commands.slice(0, 5)) {
      lines.push(`- \`${cmd}\``)
    }
    lines.push("")
  }
  
  // Working set
  if (brain.working_set.current_goal) {
    lines.push("## Current Goal")
    lines.push("")
    lines.push(brain.working_set.current_goal)
    lines.push("")
  }
  
  if (brain.working_set.current_plan.length > 0) {
    lines.push("**Plan:**")
    for (let i = 0; i < Math.min(10, brain.working_set.current_plan.length); i++) {
      lines.push(`${i + 1}. ${brain.working_set.current_plan[i]}`)
    }
    lines.push("")
  }
  
  if (brain.working_set.open_questions.length > 0) {
    lines.push("**Open questions:**")
    for (const q of brain.working_set.open_questions.slice(0, 5)) {
      lines.push(`- ${q}`)
    }
    lines.push("")
  }
  
  // Recent decisions
  if (brain.decisions.length > 0) {
    lines.push("## Recent Decisions")
    lines.push("")
    for (const d of brain.decisions.slice(-3)) {
      lines.push(`- **${d.decision}**`)
      if (d.rationale) {
        lines.push(`  - Why: ${d.rationale}`)
      }
      if (d.when) {
        lines.push(`  - When: ${d.when}`)
      }
    }
    lines.push("")
  }
  
  // Progress
  if (brain.progress.recent_changes.length > 0) {
    lines.push("## Recent Changes")
    lines.push("")
    for (const change of brain.progress.recent_changes.slice(0, 7)) {
      lines.push(`- ${change}`)
    }
    lines.push("")
  }
  
  if (brain.progress.done.length > 0) {
    lines.push("**Done:**")
    for (const item of brain.progress.done.slice(-5)) {
      lines.push(`- ${item}`)
    }
    lines.push("")
  }
  
  // Footer
  lines.push("---")
  lines.push(`*Last updated: ${brain.signals.last_updated_at}*`)
  lines.push("")
  
  return lines.join("\n")
}

export function renderCompact(brain: Brain): string {
  const parts: string[] = []
  
  if (brain.project.summary) {
    parts.push(`project=${brain.project.summary.substring(0, 50)}`)
  }
  
  if (brain.working_set.current_goal) {
    parts.push(`goal=${brain.working_set.current_goal.substring(0, 30)}`)
  }
  
  if (brain.progress.recent_changes.length > 0) {
    parts.push(`changes=${brain.progress.recent_changes.length}`)
  }
  
  if (brain.decisions.length > 0) {
    parts.push(`decisions=${brain.decisions.length}`)
  }
  
  return parts.length > 0 ? parts.join(" | ") : "(empty brain)"
}
```

### Phase 2: Plugin Implementation (Week 2-3)

#### Step 5: Create Plugin Entry Point

**src/index.ts:**
```typescript
import type { Plugin, PluginInput, Hooks } from "@opencode-ai/plugin"
import { loadBrain, saveBrain, saveEpisode } from "./brain/store"
import { renderBrainMd, renderCompact } from "./brain/render"
import { voyagerBrainTool } from "./tools/brain"

export default async function voyagerPlugin(input: PluginInput): Promise<Hooks> {
  const { directory, client } = input
  
  console.log("🧠 Voyager plugin initialized")
  
  return {
    // Subscribe to all events
    event: async ({ event }) => {
      if (event.type === "session.created") {
        await handleSessionStart(event.properties.info.id, directory, client)
      }
      
      if (event.type === "session.deleted") {
        await handleSessionEnd(event.properties.info.id, directory)
      }
    },
    
    // Track tool executions
    "tool.execute.after": async (input, output) => {
      // TODO: Record tool feedback for refinement
      console.log(`Tool executed: ${input.tool}`)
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
      
      console.log("🧠 Injected brain context into compaction")
      return output
    },
    
    // Register tools
    tool: {
      voyager_brain: voyagerBrainTool,
    },
  }
}

async function handleSessionStart(sessionId: string, directory: string, client: any) {
  const brain = await loadBrain(directory)
  
  if (!brain.working_set.current_goal) {
    console.log("🧠 No previous context to inject")
    return
  }
  
  const context = renderBrainMd(brain)
  const compact = renderCompact(brain)
  
  console.log(`🧠 Loaded brain: ${compact}`)
  
  // TODO: Inject context into session
  // This could be done via system message or initial context
}

async function handleSessionEnd(sessionId: string, directory: string) {
  const brain = await loadBrain(directory)
  
  // Update signals
  brain.signals.last_session_id = sessionId
  brain.signals.last_updated_at = new Date().toISOString()
  
  await saveBrain(brain, directory)
  await saveEpisode(brain, sessionId, directory)
  
  console.log(`🧠 Saved brain and episode for session ${sessionId}`)
}
```

#### Step 6: Implement Brain Tool

**src/tools/brain.ts:**
```typescript
import { z } from "zod"
import type { ToolDefinition } from "@opencode-ai/plugin/tool"
import { loadBrain, saveBrain } from "../brain/store"
import { renderBrainMd } from "../brain/render"

export const voyagerBrainTool: ToolDefinition = {
  name: "voyager_brain",
  description: "Manage session brain - view, update, or query memory",
  parameters: z.object({
    action: z.enum(["view", "update", "query", "resume"]).describe("Action to perform"),
    content: z.string().optional().describe("Content for update action"),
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
        // TODO: Parse content and update brain fields
        // For now, just return success
        return {
          title: "Brain Updated",
          output: "Brain update functionality coming soon",
        }
      
      case "query":
        // TODO: Search brain for relevant information
        return {
          title: "Brain Query Results",
          output: "Query functionality coming soon",
        }
      
      case "resume":
        return {
          title: "Resume Context",
          output: renderBrainMd(brain),
        }
      
      default:
        return {
          title: "Unknown Action",
          output: `Unknown action: ${action}`,
        }
    }
  },
}
```

### Phase 3: Integration (Week 3)

#### Step 7: Register Plugin in O-Code

**Update `.opencode/opencode.jsonc`:**
```jsonc
{
  "plugin": [
    "@opencode-ai/voyager"
  ],
  "voyager": {
    "enabled": true,
    "auto_resume": true,
    "brain": {
      "auto_save": true
    }
  }
}
```

#### Step 8: Test Integration

```bash
# Build the plugin
cd packages/opencode-voyager
bun run build

# Run O-Code
cd ../..
bun dev

# Test in O-Code:
# 1. Create a session
# 2. Use voyager_brain tool to view brain
# 3. Delete session and check if brain is saved
# 4. Create new session and check if context is loaded
```

---

## 📋 Testing Checklist

- [ ] Brain loads on session start
- [ ] Brain saves on session end
- [ ] Episode is created on session end
- [ ] Brain context injected on compaction
- [ ] voyager_brain tool is registered
- [ ] voyager_brain tool can view brain
- [ ] Config is loaded correctly
- [ ] Storage directory is created
- [ ] No errors in console

---

## 🐛 Common Issues

### Issue 1: Plugin not loading
**Solution:** Check that plugin is listed in `opencode.jsonc` and package is built

### Issue 2: Brain not persisting
**Solution:** Check that `.opencode/voyager/` directory has write permissions

### Issue 3: Tool not registered
**Solution:** Verify tool export in plugin hooks and check tool name

---

## 📚 References

- **Full Investigation:** `VOYAGER-INTEGRATION-INVESTIGATION.md`
- **Summary:** `VOYAGER-INTEGRATION-SUMMARY.md`
- **Original Plan:** `O-CODE-VOYAGER-INTEGRATION-PLAN.md`
- **O-Code Plugin Docs:** `packages/plugin/src/index.ts`
- **Code Voyager Docs:** `code-voyager/ARCHITECTURE.md`

---

## 🎯 Next Steps After MVP

1. Implement curriculum tool
2. Implement skills tool (basic version)
3. Add auto-resume functionality
4. Add skill retrieval (keyword search)
5. Add skill refinement
6. Write comprehensive tests
7. Write user documentation
8. Create examples

---

**Status:** Ready to implement  
**Start Date:** January 5, 2026  
**Target MVP:** End of January 2026
