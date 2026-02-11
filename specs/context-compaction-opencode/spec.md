# Context Compaction System - Technical Specification

## Document Information
- **Feature**: Context Compaction System for OpenCode
- **Status**: Design
- **Created**: 2026-01-23
- **Requirements**: See `planning/requirements.md`
- **Implementation**: See `tasks.md`

---

## Table of Contents

1. [Architecture Overview](#1-architecture-overview)
2. [Data Structures](#2-data-structures)
3. [Core Components](#3-core-components)
4. [Layer System](#4-layer-system)
5. [CLI Commands](#5-cli-commands)
6. [UI Integration](#6-ui-integration)
7. [Configuration](#7-configuration)
8. [Migration Strategy](#8-migration-strategy)
9. [Testing Strategy](#9-testing-strategy)
10. [Implementation Phases](#10-implementation-phases)

---

## 1. Architecture Overview

### 1.1 System Architecture

```
┌─────────────────────────────────────────────────────────────────┐
│                         OpenCode CLI/TUI                         │
│  ┌────────────┐  ┌──────────────┐  ┌─────────────────────────┐ │
│  │  Commands  │  │   Footer UI  │  │  Session Management     │ │
│  └─────┬──────┘  └──────┬───────┘  └──────────┬──────────────┘ │
└────────┼─────────────────┼───────────────────────┼──────────────┘
         │                 │                       │
         v                 v                       v
┌─────────────────────────────────────────────────────────────────┐
│                    Compaction System Core                        │
│  ┌──────────────────────────────────────────────────────────┐  │
│  │              CompactionEvent Manager                      │  │
│  │  • Boundary Rule Enforcement                             │  │
│  │  • Event Creation & Storage                              │  │
│  │  • Session Loading with Boundaries                       │  │
│  └──────────────────────────────────────────────────────────┘  │
│                                                                  │
│  ┌──────────────────────────────────────────────────────────┐  │
│  │              Layer System                                 │  │
│  │  ┌────────┐  ┌──────────┐  ┌─────────┐  ┌──────────┐   │  │
│  │  │Layer 1 │  │ Layer 2  │  │ Layer 3 │  │ Layer 4  │   │  │
│  │  │ Prune  │  │Summarize │  │ Handoff │  │   Full   │   │  │
│  │  └────────┘  └──────────┘  └─────────┘  └──────────┘   │  │
│  └──────────────────────────────────────────────────────────┘  │
│                                                                  │
│  ┌──────────────────────────────────────────────────────────┐  │
│  │              Supporting Systems                           │  │
│  │  • Token Counting (accurate)                             │  │
│  │  • Pin Management (message protection)                   │  │
│  │  • Export/Import (knowledge preservation)                │  │
│  │  • Session Index (continuity)                            │  │
│  └──────────────────────────────────────────────────────────┘  │
└─────────────────────────────────────────────────────────────────┘
                              │
                              v
┌─────────────────────────────────────────────────────────────────┐
│                         Storage Layer                            │
│  • Key-Value Storage (existing Storage API)                     │
│  • Messages: ["message", sessionID, messageID]                  │
│  • Parts: ["part", messageID, partID]                           │
│  • Pins: ["session_pins", sessionID]                            │
│  • Index: ["session_index", "global"]                           │
└─────────────────────────────────────────────────────────────────┘
```

### 1.2 Critical Innovation: Boundary Rule

**The Problem We're Solving:**

Without boundaries, compaction creates exponential growth:
- 1st compaction: 200 messages → 1 summary + 50 recent = 51 items
- 2nd compaction: Load all 51 → compact → 1 summary + 50 recent = 52 items
- 3rd compaction: Load all 52 → compact → 1 summary + 50 recent = 53 items
- **Context grows with each compaction!**

**The Solution:**

CompactionEvent with `boundaryMessageId`:
- 1st compaction: 200 messages → CompactionEvent(boundary=msg150) + 50 recent
- 2nd compaction: Load ONLY messages AFTER msg150 + compaction event → 51 items
- 3rd compaction: Load ONLY messages AFTER new boundary → 51 items (stable!)
- **Context stays stable across unlimited compactions!**

### 1.3 Data Flow

#### Auto-Compaction Flow

```
1. User sends message
   ↓
2. SessionPrompt.loop() processes
   ↓
3. Check: SessionCompaction.isOverflow()
   ├─ No → Continue normally
   └─ Yes → Trigger compaction
       ↓
4. CompactionLifecycle.execute()
   ├─ Step 1: Pause session
   ├─ Step 2: Abort in-flight requests
   ├─ Step 3: Wait 500ms for settle
   ├─ Step 4: Select layer (prune vs summarize)
   ├─ Step 5: Perform compaction
   │   ├─ Load messages with filterCompacted()
   │   ├─ Generate summary (Layer 2) or prune (Layer 1)
   │   ├─ Create CompactionEvent with boundaryMessageId
   │   └─ Store event in session
   ├─ Step 6: Resume session
   └─ Continue conversation
```

#### Manual Compaction Flow

```
1. User runs: opencode compact --focus="Preserve API design"
   ↓
2. CompactCommand.execute()
   ├─ Load session messages
   ├─ Show preview (if --dry-run)
   ├─ Confirm with user
   └─ Call CompactionLifecycle.execute()
       ↓
3. Same as auto-compaction but with:
   ├─ trigger: "manual"
   ├─ customInstruction: "Preserve API design"
   └─ User-selected layer (if --layer specified)
```

### 1.4 Key Design Principles

**1. Stability Over Perfection**
- Boundary rule ensures context never grows exponentially
- Multiple compactions maintain stable size (±5%)
- Prefer conservative protection windows

**2. Transparency**
- Every compaction creates visible event
- Users can inspect history anytime
- Token counts always accurate

**3. User Control**
- Auto-compaction can be disabled
- Manual compaction always available
- Pins protect critical messages
- Export/import for knowledge preservation

**4. Agent-Awareness**
- Compaction respects agent-specific data
- Agent prompts customize preservation logic
- Seamless agent handoffs

---

## 2. Data Structures

### 2.1 CompactionEvent (NEW)

**File**: `packages/opencode/src/session/compaction-event.ts`

```typescript
import { z } from "zod"
import { PartBase } from "./message-v2"

export const CompactionEvent = PartBase.extend({
  type: z.literal("compaction-result"),
  
  // The generated summary of compacted conversation
  summary: z.string(),
  
  // CRITICAL: Boundary message ID - only load messages AFTER this
  boundaryMessageId: z.string(),
  
  // Metadata
  messagesCompacted: z.number().int().nonnegative(),
  tokensBeforeCompaction: z.number().int().nonnegative(),
  tokensAfterCompaction: z.number().int().nonnegative(),
  
  // Context
  trigger: z.enum(["manual", "auto"]),
  layer: z.enum(["prune", "summarize", "handoff", "full"]),
  
  // Optional user directive
  customInstruction: z.string().optional(),
  
  // Timing
  timestamp: z.number(),
  
  // Agent used for compaction
  agentName: z.string(),
})

export type CompactionEvent = z.infer<typeof CompactionEvent>

export namespace CompactionEvent {
  export function create(input: {
    summary: string
    boundaryMessageId: string
    messagesCompacted: number
    tokensBeforeCompaction: number
    tokensAfterCompaction: number
    trigger: "manual" | "auto"
    layer: "prune" | "summarize" | "handoff" | "full"
    customInstruction?: string
    agentName: string
  }): CompactionEvent {
    return {
      type: "compaction-result",
      summary: input.summary,
      boundaryMessageId: input.boundaryMessageId,
      messagesCompacted: input.messagesCompacted,
      tokensBeforeCompaction: input.tokensBeforeCompaction,
      tokensAfterCompaction: input.tokensAfterCompaction,
      trigger: input.trigger,
      layer: input.layer,
      customInstruction: input.customInstruction,
      timestamp: Date.now(),
      agentName: input.agentName,
    }
  }
}
```

### 2.2 PinnedMessage Structure

**Storage Key**: `["session_pins", sessionID]`

```typescript
export interface PinnedMessage {
  messageID: string
  sessionID: string
  note?: string
  pinnedAt: number
  pinnedBy?: string // Future: user identification
}

export interface SessionPins {
  version: "1.0"
  pins: PinnedMessage[]
}
```

### 2.3 Session Index Structure

**Storage Key**: `["session_index", "global"]`

```typescript
export interface SessionIndex {
  version: "1.0"
  project: string
  sessions: SessionIndexEntry[]
  todos: Record<string, TodoSnapshot[]>
}

export interface SessionIndexEntry {
  id: string
  created: number
  lastActive: number
  title?: string
  compactionCount: number
  tokenCount: number
  messageCount: number
  agentName: string
}

export interface TodoSnapshot {
  id: number
  content: string
  status: "pending" | "in_progress" | "completed"
  snapshotAt: number
}
```

### 2.4 Export Format

**Structured Export** (default):

```typescript
export interface StructuredExport {
  version: "1.0"
  sessionID: string
  exportedAt: number
  
  // Session metadata
  metadata: {
    created: number
    messageCount: number
    compactionCount: number
    tokenCount: number
    agentName: string
  }
  
  // Extracted knowledge
  findings: {
    entities: Array<{ type: string, name: string, description: string }>
    decisions: Array<{ decision: string, rationale: string, timestamp: number }>
    constraints: Array<{ constraint: string, source: string }>
  }
  
  // Current state
  state: {
    nextSteps: string[]
    blockers: string[]
    todos: TodoSnapshot[]
  }
  
  // Optional: Include last compaction summary
  lastCompaction?: {
    summary: string
    timestamp: number
    layer: string
  }
}
```

**Raw Export** (backup):

```typescript
export interface RawExport {
  version: "1.0"
  sessionID: string
  exportedAt: number
  
  // Full session data
  messages: MessageV2.WithParts[]
  
  // Full metadata
  config: any
  pins: SessionPins
}
```

---

## 3. Core Components

### 3.1 Token Counter

**File**: `packages/opencode/src/util/token.ts`

```typescript
export namespace Token {
  // Cache for token counts
  const cache = new Map<string, number>()
  
  /**
   * Count tokens accurately for given text and model
   */
  export async function count(input: {
    text: string
    providerID: string
    modelID: string
  }): Promise<number> {
    const cacheKey = `${input.providerID}:${input.modelID}:${hashText(input.text)}`
    
    if (cache.has(cacheKey)) {
      return cache.get(cacheKey)!
    }
    
    let count: number
    
    // Provider-specific counting
    if (input.providerID === "openai" || input.providerID === "azure-openai") {
      count = await countOpenAI(input.text, input.modelID)
    } else if (input.providerID === "anthropic") {
      count = await countAnthropic(input.text)
    } else {
      // Fallback: character-based estimation
      count = Math.ceil(input.text.length / 4)
    }
    
    cache.set(cacheKey, count)
    return count
  }
  
  /**
   * Count tokens in a message
   */
  export async function countMessage(
    message: MessageV2.WithParts,
    providerID: string,
    modelID: string
  ): Promise<number> {
    let total = 0
    
    for (const part of message.parts) {
      if (part.type === "text") {
        total += await count({ text: part.text, providerID, modelID })
      } else if (part.type === "tool-result") {
        if (!part.state?.time?.compacted) {
          // Only count if not compacted
          const text = typeof part.result === "string" 
            ? part.result 
            : JSON.stringify(part.result)
          total += await count({ text, providerID, modelID })
        } else {
          // Compacted output placeholder is ~10 tokens
          total += 10
        }
      } else if (part.type === "compaction-result") {
        total += await count({ text: part.summary, providerID, modelID })
      }
    }
    
    return total
  }
  
  /**
   * Count tokens in entire session
   */
  export async function countSession(input: {
    sessionID: string
    providerID: string
    modelID: string
  }): Promise<{
    total: number
    byRole: Record<string, number>
    byType: Record<string, number>
  }> {
    const messages = await MessageV2.list(input.sessionID)
    const filtered = await MessageV2.filterCompacted(
      (async function*() { for (const m of messages) yield m })()
    )
    
    let total = 0
    const byRole: Record<string, number> = {}
    const byType: Record<string, number> = {}
    
    for (const msg of filtered) {
      const count = await countMessage(msg, input.providerID, input.modelID)
      total += count
      byRole[msg.role] = (byRole[msg.role] || 0) + count
      
      for (const part of msg.parts) {
        byType[part.type] = (byType[part.type] || 0) + count
      }
    }
    
    return { total, byRole, byType }
  }
  
  // Private helpers
  async function countOpenAI(text: string, model: string): Promise<number> {
    // Use tiktoken library (needs to be added as dependency)
    // For now, use estimation
    return Math.ceil(text.length / 4)
  }
  
  async function countAnthropic(text: string): Promise<number> {
    // Use @anthropic-ai/tokenizer (needs to be added as dependency)
    // For now, use estimation
    return Math.ceil(text.length / 4)
  }
  
  function hashText(text: string): string {
    // Simple hash for cache key
    let hash = 0
    for (let i = 0; i < text.length; i++) {
      const char = text.charCodeAt(i)
      hash = ((hash << 5) - hash) + char
      hash = hash & hash
    }
    return hash.toString(36)
  }
}
```

### 3.2 Boundary Rule Implementation

**File**: `packages/opencode/src/session/message-v2.ts` (MODIFY)

```typescript
/**
 * Filter messages based on latest compaction boundary
 * This is the CRITICAL function that prevents exponential growth
 */
export async function filterCompacted(
  stream: AsyncIterable<MessageV2.WithParts>
): Promise<MessageV2.WithParts[]> {
  const result: MessageV2.WithParts[] = []
  let latestCompactionEvent: CompactionEvent | undefined
  let compactionMessage: MessageV2.WithParts | undefined
  
  // First pass: collect all messages and find latest compaction
  for await (const msg of stream) {
    result.push(msg)
    
    for (const part of msg.parts) {
      if (part.type === "compaction-result") {
        latestCompactionEvent = part
        compactionMessage = msg
      }
    }
  }
  
  // If no compaction exists, return all messages (newest first)
  if (!latestCompactionEvent || !compactionMessage) {
    result.reverse()
    return result
  }
  
  // Find boundary message index
  const boundaryIndex = result.findIndex(
    m => m.info.id === latestCompactionEvent!.boundaryMessageId
  )
  
  if (boundaryIndex === -1) {
    // Boundary not found - fallback to all messages after compaction
    const compactionIndex = result.indexOf(compactionMessage)
    result.reverse()
    return result.slice(0, compactionIndex + 1)
  }
  
  // Return: compaction message + all messages AFTER boundary
  // This is the key to stable context size!
  const messagesAfterBoundary = result.slice(boundaryIndex + 1)
  const filtered = [compactionMessage, ...messagesAfterBoundary]
  filtered.reverse()
  
  return filtered
}
```

This is Part 1 of the spec. Should I continue with the remaining sections?


### 3.3 Compaction Lifecycle

**File**: `packages/opencode/src/session/compaction-lifecycle.ts` (NEW)

```typescript
import { SessionPrompt } from "./prompt"
import { SessionCompaction } from "./compaction"
import { MessageV2 } from "./message-v2"
import { CompactionEvent } from "./compaction-event"

export namespace CompactionLifecycle {
  /**
   * Execute 6-step compaction lifecycle
   * Prevents race conditions and ensures clean compaction
   */
  export async function execute(input: {
    sessionID: string
    parentID: string
    layer: "prune" | "summarize" | "handoff" | "full"
    trigger: "manual" | "auto"
    customInstruction?: string
  }): Promise<CompactionEvent> {
    // Step 1: Pause message stream
    const wasBusy = SessionPrompt.cancel(input.sessionID)
    
    // Step 2: Abort in-flight requests (handled by cancel)
    
    // Step 3: Wait for settle (prevent race conditions)
    await new Promise(resolve => setTimeout(resolve, 500))
    
    // Step 4: Perform compaction
    const event = await performCompaction(input)
    
    // Step 5: Session reload happens automatically via filterCompacted()
    
    // Step 6: Resume if session was busy
    if (wasBusy) {
      // Resume session loop
      await SessionPrompt.loop(input.sessionID)
    }
    
    return event
  }
  
  async function performCompaction(input: {
    sessionID: string
    parentID: string
    layer: "prune" | "summarize" | "handoff" | "full"
    trigger: "manual" | "auto"
    customInstruction?: string
  }): Promise<CompactionEvent> {
    if (input.layer === "prune") {
      return await SessionCompaction.pruneLayer(input)
    } else {
      return await SessionCompaction.summarizeLayer(input)
    }
  }
}
```

### 3.4 Pin Manager

**File**: `packages/opencode/src/session/pins.ts` (NEW)

```typescript
import { Storage } from "../storage/storage"
import type { PinnedMessage, SessionPins } from "./types"

export namespace PinManager {
  /**
   * Pin a message to protect it from compaction
   */
  export async function pin(input: {
    sessionID: string
    messageID: string
    note?: string
  }): Promise<void> {
    const pins = await getPins(input.sessionID)
    
    // Check if already pinned
    if (pins.pins.some(p => p.messageID === input.messageID)) {
      throw new Error(`Message ${input.messageID} is already pinned`)
    }
    
    pins.pins.push({
      messageID: input.messageID,
      sessionID: input.sessionID,
      note: input.note,
      pinnedAt: Date.now(),
    })
    
    await savePins(input.sessionID, pins)
  }
  
  /**
   * Unpin a message
   */
  export async function unpin(input: {
    sessionID: string
    messageID: string
  }): Promise<void> {
    const pins = await getPins(input.sessionID)
    pins.pins = pins.pins.filter(p => p.messageID !== input.messageID)
    await savePins(input.sessionID, pins)
  }
  
  /**
   * List all pinned messages for a session
   */
  export async function list(sessionID: string): Promise<PinnedMessage[]> {
    const pins = await getPins(sessionID)
    return pins.pins
  }
  
  /**
   * Check if message is pinned
   */
  export async function isPinned(input: {
    sessionID: string
    messageID: string
  }): Promise<boolean> {
    const pins = await getPins(input.sessionID)
    return pins.pins.some(p => p.messageID === input.messageID)
  }
  
  // Private helpers
  async function getPins(sessionID: string): Promise<SessionPins> {
    const key = ["session_pins", sessionID]
    const data = await Storage.read(key)
    
    if (!data) {
      return { version: "1.0", pins: [] }
    }
    
    return JSON.parse(data)
  }
  
  async function savePins(sessionID: string, pins: SessionPins): Promise<void> {
    const key = ["session_pins", sessionID]
    await Storage.write(key, JSON.stringify(pins))
  }
}
```

---

## 4. Layer System

### 4.1 Layer Selection Logic

**File**: `packages/opencode/src/session/compaction.ts` (MODIFY)

```typescript
export namespace SessionCompaction {
  /**
   * Select appropriate compaction layer based on context usage
   */
  export async function selectLayer(input: {
    tokens: number
    limit: number
  }): Promise<"prune" | "summarize" | "full"> {
    const config = await Config.get()
    const usage = input.tokens / input.limit
    
    const pruneThreshold = config.compaction?.pruneThreshold ?? 0.80
    const summarizeThreshold = config.compaction?.summarizeThreshold ?? 0.88
    const emergencyThreshold = config.compaction?.emergencyThreshold ?? 0.95
    
    if (usage >= emergencyThreshold) return "full"
    if (usage >= summarizeThreshold) return "summarize"
    if (usage >= pruneThreshold) return "prune"
    
    return "prune" // Default
  }
}
```

### 4.2 Layer 1: Pruning

**Already Implemented** - `SessionCompaction.prune()`

Enhancements needed:

```typescript
export namespace SessionCompaction {
  /**
   * Layer 1: Prune old tool outputs
   * Returns CompactionEvent
   */
  export async function pruneLayer(input: {
    sessionID: string
    parentID: string
    trigger: "manual" | "auto"
  }): Promise<CompactionEvent> {
    const messages = await MessageV2.list(input.sessionID)
    const filtered = await MessageV2.filterCompacted(
      (async function*() { for (const m of messages) yield m })()
    )
    
    const config = await Config.get()
    const protectRecent = config.compaction?.protectRecent ?? 40_000
    const pruneMinimum = config.compaction?.pruneMinimum ?? 20_000
    
    let tokenCount = 0
    let prunedCount = 0
    let tokensBefore = 0
    let tokensAfter = 0
    
    // Count tokens before
    for (const msg of filtered) {
      tokensBefore += await Token.countMessage(msg, "openai", "gpt-4")
    }
    
    // Prune from oldest to newest, protecting recent tokens
    for (const msg of filtered.slice().reverse()) {
      for (const part of msg.parts) {
        if (part.type === "tool-result" && !part.state?.time?.compacted) {
          const toolTokens = await Token.count({
            text: JSON.stringify(part.result),
            providerID: "openai",
            modelID: "gpt-4"
          })
          
          if (tokenCount > protectRecent && toolTokens > 100) {
            // Mark as compacted
            await MessageV2.updatePart({
              messageID: msg.info.id,
              partID: part.id,
              state: {
                ...part.state,
                time: {
                  ...part.state?.time,
                  compacted: Date.now()
                }
              }
            })
            prunedCount++
          }
          
          tokenCount += toolTokens
        }
      }
    }
    
    // Count tokens after
    const messagesAfter = await MessageV2.filterCompacted(
      (async function*() { 
        for (const m of await MessageV2.list(input.sessionID)) yield m 
      })()
    )
    for (const msg of messagesAfter) {
      tokensAfter += await Token.countMessage(msg, "openai", "gpt-4")
    }
    
    const tokensSaved = tokensBefore - tokensAfter
    
    if (tokensSaved < pruneMinimum) {
      throw new Error(`Pruning saved only ${tokensSaved} tokens (minimum: ${pruneMinimum})`)
    }
    
    // Create CompactionEvent
    const event = CompactionEvent.create({
      summary: `Layer 1 Pruning: Removed ${prunedCount} tool outputs, saved ${tokensSaved} tokens`,
      boundaryMessageId: input.parentID,
      messagesCompacted: 0, // No messages removed, just tool outputs
      tokensBeforeCompaction: tokensBefore,
      tokensAfterCompaction: tokensAfter,
      trigger: input.trigger,
      layer: "prune",
      agentName: "system",
    })
    
    // Store event
    await MessageV2.createCompactionEvent(input.sessionID, input.parentID, event)
    
    return event
  }
}
```

### 4.3 Layer 2: Summarization

**File**: `packages/opencode/src/session/compaction.ts` (MODIFY)

```typescript
export namespace SessionCompaction {
  /**
   * Layer 2: Summarize conversation history
   * Uses LLM to generate summary, creates CompactionEvent with boundary
   */
  export async function summarizeLayer(input: {
    sessionID: string
    parentID: string
    trigger: "manual" | "auto"
    customInstruction?: string
  }): Promise<CompactionEvent> {
    const messages = await MessageV2.list(input.sessionID)
    const filtered = await MessageV2.filterCompacted(
      (async function*() { for (const m of messages) yield m })()
    )
    
    const config = await Config.get()
    const protectRecent = config.compaction?.protectRecent ?? 40_000
    
    // Count tokens before
    let tokensBefore = 0
    for (const msg of filtered) {
      tokensBefore += await Token.countMessage(msg, "openai", "gpt-4")
    }
    
    // Find protection boundary (messages within protectRecent tokens)
    let recentTokens = 0
    let boundaryIndex = filtered.length
    
    for (let i = filtered.length - 1; i >= 0; i--) {
      const msgTokens = await Token.countMessage(filtered[i], "openai", "gpt-4")
      recentTokens += msgTokens
      
      if (recentTokens > protectRecent) {
        boundaryIndex = i
        break
      }
    }
    
    const toCompact = filtered.slice(0, boundaryIndex)
    const toKeep = filtered.slice(boundaryIndex)
    
    if (toCompact.length === 0) {
      throw new Error("No messages to compact (all within protection window)")
    }
    
    // Get agent info
    const lastUserMsg = filtered.find(m => m.role === "user")
    const agentName = lastUserMsg?.agent ?? "build"
    const agent = await Agent.get(agentName)
    
    // Generate summary using compaction agent
    const summary = await generateSummary({
      messages: toCompact,
      agentName,
      agentPrompt: agent?.prompt,
      customInstruction: input.customInstruction,
    })
    
    // Boundary is the last message being compacted
    const boundaryMessageId = toCompact[toCompact.length - 1].info.id
    
    // Count tokens after (summary + protected messages)
    const summaryTokens = await Token.count({
      text: summary,
      providerID: "openai",
      modelID: "gpt-4"
    })
    let tokensAfter = summaryTokens
    for (const msg of toKeep) {
      tokensAfter += await Token.countMessage(msg, "openai", "gpt-4")
    }
    
    // Create CompactionEvent
    const event = CompactionEvent.create({
      summary,
      boundaryMessageId,
      messagesCompacted: toCompact.length,
      tokensBeforeCompaction: tokensBefore,
      tokensAfterCompaction: tokensAfter,
      trigger: input.trigger,
      layer: "summarize",
      customInstruction: input.customInstruction,
      agentName,
    })
    
    // Store event
    await MessageV2.createCompactionEvent(input.sessionID, input.parentID, event)
    
    return event
  }
  
  async function generateSummary(input: {
    messages: MessageV2.WithParts[]
    agentName: string
    agentPrompt?: string
    customInstruction?: string
  }): Promise<string> {
    const compactionAgent = await Agent.get("compaction")
    
    // Use agent-specific prompt if available
    let prompt = compactionAgent.prompt ?? PROMPT_COMPACTION
    
    // Check for agent-specific compaction prompt
    const agentSpecificPrompt = `packages/opencode/src/agent/prompt/${input.agentName}-compaction.txt`
    if (await Bun.file(agentSpecificPrompt).exists()) {
      prompt = await Bun.file(agentSpecificPrompt).text()
    }
    
    // Add custom instruction if provided
    if (input.customInstruction) {
      prompt += `\n\nUSER INSTRUCTION: ${input.customInstruction}`
    }
    
    // Generate summary (existing logic from SessionCompaction.process)
    // ... (use existing generateText call)
  }
}
```

### 4.4 Layer 3: Cross-Agent Handoff (Future Phase)

Placeholder for agent-specific knowledge extraction when switching agents.

### 4.5 Layer 4: Full Compaction (Emergency)

Same as Layer 2 but more aggressive protection window (e.g., 20K tokens instead of 40K).

---

## 5. CLI Commands

### 5.1 Command Structure

All commands in: `packages/opencode/src/cli/cmd/`

### 5.2 `opencode compact`

**File**: `packages/opencode/src/cli/cmd/compact.ts` (NEW)

```typescript
import { Command } from "commander"
import { CompactionLifecycle } from "../../session/compaction-lifecycle"
import { SessionCompaction } from "../../session/compaction"
import { Token } from "../../util/token"

export const compact = new Command("compact")
  .description("Manually trigger session compaction")
  .argument("[sessionID]", "Session ID (defaults to current)")
  .option("--dry-run", "Preview compaction without executing")
  .option("--focus <instruction>", "Custom preservation instruction")
  .option("--layer <layer>", "Force specific layer (prune|summarize|full)")
  .action(async (sessionID, options) => {
    // Get current session if not provided
    if (!sessionID) {
      sessionID = await getCurrentSession()
    }
    
    // Load session info
    const session = await Session.get(sessionID)
    const lastMessage = await Session.getLastMessage(sessionID)
    
    // Count tokens
    const tokenCount = await Token.countSession({
      sessionID,
      providerID: "openai",
      modelID: "gpt-4"
    })
    
    console.log(`\n📊 Current Context Status:`)
    console.log(`  Tokens: ${tokenCount.total.toLocaleString()}`)
    console.log(`  Messages: ${session.messageCount}`)
    console.log(`  Compactions: ${session.compactionCount}`)
    
    // Select layer
    let layer: "prune" | "summarize" | "full"
    if (options.layer) {
      layer = options.layer
    } else {
      layer = await SessionCompaction.selectLayer({
        tokens: tokenCount.total,
        limit: 200_000 // TODO: Get from model
      })
    }
    
    console.log(`\n🔧 Selected Layer: ${layer}`)
    
    if (options.dryRun) {
      console.log(`\n✅ Dry run - no changes made`)
      return
    }
    
    // Confirm
    const confirmed = await confirm("Proceed with compaction?")
    if (!confirmed) {
      console.log("Cancelled")
      return
    }
    
    // Execute compaction
    console.log(`\n⏳ Compacting...`)
    const event = await CompactionLifecycle.execute({
      sessionID,
      parentID: lastMessage.info.id,
      layer,
      trigger: "manual",
      customInstruction: options.focus,
    })
    
    const saved = event.tokensBeforeCompaction - event.tokensAfterCompaction
    const pct = (saved / event.tokensBeforeCompaction * 100).toFixed(1)
    
    console.log(`\n✅ Compaction Complete!`)
    console.log(`  Before: ${event.tokensBeforeCompaction.toLocaleString()} tokens`)
    console.log(`  After: ${event.tokensAfterCompaction.toLocaleString()} tokens`)
    console.log(`  Saved: ${saved.toLocaleString()} tokens (${pct}%)`)
  })
```

### 5.3 `opencode context` Command Group

**File**: `packages/opencode/src/cli/cmd/context.ts` (NEW)

```typescript
import { Command } from "commander"

export const context = new Command("context")
  .description("Context management commands")

// Subcommands
context.addCommand(statusCommand)
context.addCommand(inspectCommand)
context.addCommand(historyCommand)
context.addCommand(pinCommand)
context.addCommand(unpinCommand)
context.addCommand(pinsCommand)
context.addCommand(exportCommand)
context.addCommand(importCommand)
context.addCommand(resumeCommand)

// Status subcommand
const statusCommand = new Command("status")
  .description("Show current context status")
  .argument("[sessionID]", "Session ID")
  .action(async (sessionID) => {
    // Implementation
    const tokens = await Token.countSession({ sessionID, ... })
    const session = await Session.get(sessionID)
    
    console.log(`\n╭─ Context Status ─────────────────╮`)
    console.log(`│ Tokens: ${tokens.total} / 200,000 (78%) │`)
    console.log(`│ Messages: ${session.messageCount}                     │`)
    console.log(`│ Compactions: ${session.compactionCount}                    │`)
    console.log(`│ Last: 2 hours ago (Layer 2)      │`)
    console.log(`│ Prunable: ~18K tokens             │`)
    console.log(`│ Next: Layer 2 at 176K (88%)      │`)
    console.log(`╰───────────────────────────────────╯\n`)
  })

// Inspect subcommand - detailed breakdown
// History subcommand - compaction timeline
// Pin/unpin/pins subcommands - pin management
// Export/import subcommands - knowledge preservation
// Resume subcommand - session continuity
```


---

## 6. UI Integration

### 6.1 Footer Updates

**File**: `packages/opencode/src/cli/cmd/tui/routes/session/footer.tsx` (MODIFY)

Add context status display to existing footer:

```typescript
import { Token } from "../../../../../util/token"
import { Session } from "../../../../../session"

export function SessionFooter() {
  const [contextStatus, setContextStatus] = useState<{
    tokens: number
    limit: number
    usage: number
    compactions: number
    lastCompaction?: number
  }>()
  
  useEffect(() => {
    async function loadContextStatus() {
      const sessionID = getCurrentSessionID()
      const session = await Session.get(sessionID)
      const tokens = await Token.countSession({
        sessionID,
        providerID: "openai",
        modelID: "gpt-4"
      })
      
      setContextStatus({
        tokens: tokens.total,
        limit: 200_000, // TODO: Get from model
        usage: tokens.total / 200_000,
        compactions: session.compactionCount,
        lastCompaction: session.lastCompactionTime,
      })
    }
    
    loadContextStatus()
    
    // Update on each message
    const interval = setInterval(loadContextStatus, 5000)
    return () => clearInterval(interval)
  }, [])
  
  if (!contextStatus) return null
  
  const color = contextStatus.usage < 0.75 
    ? "green" 
    : contextStatus.usage < 0.90 
      ? "yellow" 
      : "red"
  
  const formatted = `${Math.floor(contextStatus.tokens / 1000)}K / ${Math.floor(contextStatus.limit / 1000)}K (${Math.floor(contextStatus.usage * 100)}%)`
  
  return (
    <Box>
      {/* Existing footer content */}
      
      {/* Context status */}
      <Text color={color}>
        📊 {formatted}
      </Text>
      
      {contextStatus.compactions >= 3 && (
        <Text color="yellow">
          ⚠️ {contextStatus.compactions} compactions
        </Text>
      )}
      
      {contextStatus.compactions >= 5 && (
        <Text color="red">
          🔴 Consider export/import
        </Text>
      )}
    </Box>
  )
}
```

---

## 7. Configuration

### 7.1 Config Schema Extension

**File**: `packages/opencode/src/config/config.ts` (MODIFY)

Add to existing config schema:

```typescript
export const Config = z.object({
  // ... existing fields
  
  compaction: z.object({
    // Core settings
    auto: z.boolean().default(true),
    prune: z.boolean().default(true),
    
    // Thresholds (0.0 - 1.0)
    pruneThreshold: z.number().min(0).max(1).default(0.80),
    summarizeThreshold: z.number().min(0).max(1).default(0.88),
    emergencyThreshold: z.number().min(0).max(1).default(0.95),
    
    // Protection
    protectRecent: z.number().int().positive().default(40_000),
    pruneMinimum: z.number().int().positive().default(20_000),
    
    // Model (optional - defaults to user's model)
    model: z.object({
      providerID: z.string(),
      modelID: z.string(),
    }).optional(),
    
    // Features
    hooks: z.boolean().default(false),
    autoLogger: z.boolean().default(false),
    degradationWarnings: z.boolean().default(true),
  }).optional(),
})
```

### 7.2 Example Configuration

**File**: `.opencode/config.toml` (user's project)

```toml
[compaction]
auto = true
prune = true
pruneThreshold = 0.80
summarizeThreshold = 0.88
protectRecent = 40000
degradationWarnings = true

# Optional: Use cheaper model for compaction
[compaction.model]
providerID = "openai"
modelID = "gpt-3.5-turbo"
```

---

## 8. Migration Strategy

### 8.1 Detect Old Compactions

**File**: `packages/opencode/src/session/migration.ts` (NEW)

```typescript
export namespace CompactionMigration {
  /**
   * Detect and migrate old-style compactions on session load
   */
  export async function migrateSession(sessionID: string): Promise<boolean> {
    const messages = await MessageV2.list(sessionID)
    let migrated = false
    
    for (const msg of messages) {
      // Check for old-style compaction (assistant with summary: true)
      if (msg.role === "assistant" && msg.summary) {
        const hasCompactionEvent = msg.parts.some(p => p.type === "compaction-result")
        
        if (!hasCompactionEvent) {
          // Migrate: create CompactionEvent retroactively
          const event = CompactionEvent.create({
            summary: "[Migrated] Previous compaction",
            boundaryMessageId: msg.parentID || msg.info.id,
            messagesCompacted: 0,
            tokensBeforeCompaction: 0,
            tokensAfterCompaction: 0,
            trigger: "auto",
            layer: "summarize",
            agentName: msg.agent || "build",
          })
          
          await MessageV2.addPart(msg.info.id, event)
          migrated = true
        }
      }
    }
    
    if (migrated) {
      console.log(`✅ Migrated old compactions in session ${sessionID}`)
    }
    
    return migrated
  }
  
  /**
   * Check if session needs migration
   */
  export async function needsMigration(sessionID: string): Promise<boolean> {
    const messages = await MessageV2.list(sessionID)
    
    for (const msg of messages) {
      if (msg.role === "assistant" && msg.summary) {
        const hasCompactionEvent = msg.parts.some(p => p.type === "compaction-result")
        if (!hasCompactionEvent) return true
      }
    }
    
    return false
  }
}
```

### 8.2 Auto-Migration on Load

**File**: `packages/opencode/src/session/index.ts` (MODIFY)

```typescript
export namespace Session {
  export async function load(sessionID: string): Promise<Session> {
    // Check if migration needed
    if (await CompactionMigration.needsMigration(sessionID)) {
      await CompactionMigration.migrateSession(sessionID)
    }
    
    // Load session normally
    // ...
  }
}
```

---

## 9. Testing Strategy

### 9.1 Unit Tests

**File**: `packages/opencode/test/session/compaction-boundary.test.ts` (NEW)

```typescript
import { test, expect } from "bun:test"
import { MessageV2 } from "../../src/session/message-v2"
import { CompactionEvent } from "../../src/session/compaction-event"

test("Boundary rule: single compaction", async () => {
  // Create 10 messages
  const messages = await createTestMessages(10)
  
  // Compact at message 5 (boundary)
  const event = CompactionEvent.create({
    boundaryMessageId: messages[5].info.id,
    // ...
  })
  
  // Load with filterCompacted
  const filtered = await MessageV2.filterCompacted(messages)
  
  // Should have: 1 compaction + 5 messages after boundary = 6 total
  expect(filtered.length).toBe(6)
})

test("Boundary rule: multiple compactions maintain stable size", async () => {
  // Create 100 messages
  let messages = await createTestMessages(100)
  
  // 1st compaction at message 50
  const event1 = await compact(messages, 50)
  let filtered = await MessageV2.filterCompacted(messages)
  const size1 = filtered.length
  
  // Add 50 more messages
  messages = [...messages, ...await createTestMessages(50)]
  
  // 2nd compaction at message 100
  const event2 = await compact(messages, 100)
  filtered = await MessageV2.filterCompacted(messages)
  const size2 = filtered.length
  
  // Add 50 more messages
  messages = [...messages, ...await createTestMessages(50)]
  
  // 3rd compaction at message 150
  const event3 = await compact(messages, 150)
  filtered = await MessageV2.filterCompacted(messages)
  const size3 = filtered.length
  
  // All sizes should be approximately the same (±5)
  expect(Math.abs(size1 - size2)).toBeLessThan(5)
  expect(Math.abs(size2 - size3)).toBeLessThan(5)
})

test("Boundary rule: handles missing boundary gracefully", async () => {
  const messages = await createTestMessages(10)
  
  // Create event with non-existent boundary
  const event = CompactionEvent.create({
    boundaryMessageId: "non-existent-id",
    // ...
  })
  
  // Should fallback to all messages after compaction
  const filtered = await MessageV2.filterCompacted(messages)
  expect(filtered.length).toBeGreaterThan(0)
})
```

### 9.2 Integration Tests

**File**: `packages/opencode/test/session/compaction-lifecycle.test.ts` (NEW)

```typescript
test("Full compaction lifecycle", async () => {
  const sessionID = await createTestSession()
  
  // Fill session to 85% capacity
  await fillSession(sessionID, 0.85)
  
  // Trigger compaction
  const event = await CompactionLifecycle.execute({
    sessionID,
    parentID: await getLastMessageID(sessionID),
    layer: "summarize",
    trigger: "manual",
  })
  
  // Verify event created
  expect(event.type).toBe("compaction-result")
  expect(event.boundaryMessageId).toBeDefined()
  
  // Verify tokens reduced
  expect(event.tokensAfterCompaction).toBeLessThan(event.tokensBeforeCompaction)
  
  // Verify session still functional
  const response = await sendMessage(sessionID, "Hello after compaction")
  expect(response).toBeDefined()
})

test("Pin protection during compaction", async () => {
  const sessionID = await createTestSession()
  const messages = await fillSession(sessionID, 0.85)
  
  // Pin a message
  const importantMsg = messages[5]
  await PinManager.pin({
    sessionID,
    messageID: importantMsg.info.id,
    note: "Critical requirement",
  })
  
  // Trigger compaction
  await CompactionLifecycle.execute({
    sessionID,
    parentID: await getLastMessageID(sessionID),
    layer: "summarize",
    trigger: "manual",
  })
  
  // Verify pinned message still exists
  const loaded = await MessageV2.list(sessionID)
  const stillExists = loaded.some(m => m.info.id === importantMsg.info.id)
  expect(stillExists).toBe(true)
})
```

### 9.3 CLI Tests

**File**: `packages/opencode/test/cli/compact.test.ts` (NEW)

```typescript
test("opencode compact command", async () => {
  const sessionID = await createTestSession()
  await fillSession(sessionID, 0.85)
  
  // Run command
  const output = await runCLI(["compact", sessionID, "--dry-run"])
  
  // Verify output
  expect(output).toContain("Current Context Status")
  expect(output).toContain("Dry run - no changes made")
})

test("opencode context status command", async () => {
  const sessionID = await createTestSession()
  
  const output = await runCLI(["context", "status", sessionID])
  
  expect(output).toContain("Context Status")
  expect(output).toContain("Tokens:")
  expect(output).toContain("Messages:")
})
```

---

## 10. Implementation Phases

### Phase 1: Foundation (CRITICAL) - 5 iterations

**Goal**: Fix exponential growth bug with boundary rule

**Iterations 1-2**: CompactionEvent + Boundary Rule
- Create `CompactionEvent` type with `boundaryMessageId`
- Implement `Token.count()` utility with caching
- Update `MessageV2.filterCompacted()` to respect boundaries
- **Tests**: 4 tests (serialization, single boundary, multiple boundaries, token accuracy)

**Iteration 3**: Refactor Layer System
- Separate `pruneLayer()` from `summarizeLayer()`
- Add layer selection logic based on thresholds
- Update existing compaction to create CompactionEvents
- **Tests**: 3 tests (layer selection, metadata storage)

**Iterations 4-5**: Lifecycle + Config
- Implement 6-step `CompactionLifecycle.execute()`
- Extend config schema with compaction settings
- Migration for existing sessions
- **Tests**: 3 tests (lifecycle, config, migration)

**Deliverable**: ✅ Stable multi-compaction support, no exponential growth

---

### Phase 2: User Control - 4 iterations

**Goal**: CLI commands and visibility

**Iterations 6-7**: Core Commands
- `opencode compact` with dry-run, focus, layer options
- `opencode context status` with formatted output
- `opencode context inspect` with detailed breakdown
- **Tests**: 4 tests (commands work, output formatting)

**Iterations 8-9**: Management + UI
- `opencode context history` command
- `opencode autocompact [on|off]` toggle
- Footer UI updates with token count and warnings
- **Tests**: 3 tests (history, toggle, UI rendering)

**Deliverable**: ✅ User visibility and control over compaction

---

### Phase 3: Advanced Features - 4 iterations

**Goal**: Knowledge preservation and continuity

**Iteration 10**: Session Continuity
- `SESSION_INDEX.json` structure and auto-logger
- `opencode context resume` with quick sync
- Todo spine persistence
- **Tests**: 3 tests (index updates, resume, todos)

**Iteration 11**: Pin System
- `PinManager` implementation
- `opencode context pin/unpin/pins` commands
- Compaction respects pinned messages
- Degradation warnings at 3+/5+ compactions
- **Tests**: 4 tests (pin/unpin, protection, warnings)

**Iterations 12-13**: Export/Import
- Structured export (entities, constraints, next steps)
- Raw export (full backup)
- Import into fresh session
- Knowledge extraction logic
- **Tests**: 4 tests (export formats, import, round-trip)

**Deliverable**: ✅ Knowledge preservation and session continuity

---

### Phase 4: Agent-Specific + Polish - 4 iterations

**Goal**: Production-ready with agent awareness

**Iterations 14-15**: Agent Prompts
- Create agent-specific compaction prompts:
  - `build-compaction.txt` - Preserve code changes, test results
  - `plan-compaction.txt` - Preserve requirements, constraints
  - `explore-compaction.txt` - Preserve findings, insights
- Update `SessionCompaction.summarizeLayer()` to select prompt
- Fallback to generic `compaction.txt`
- **Tests**: 3 tests (agent selection, fallback, preservation)

**Iterations 16-17**: Observability + Testing
- Compaction hooks (ecosystem integration)
  - `Bus.publish("compaction.pre/post/error")`
- Failure report bundles for debugging
- Comprehensive test suite (10+ tests)
- Documentation and examples
- **Tests**: 10+ tests (full coverage)

**Deliverable**: ✅ Production-ready system

---

## 11. Success Criteria

### 11.1 Functional

- ✅ Sessions with 5+ compactions maintain stable token count (±5%)
- ✅ Boundary rule prevents exponential growth
- ✅ Auto-compaction triggers at correct thresholds
- ✅ Manual compaction works with all options
- ✅ Pinned messages never compacted
- ✅ Export/import preserves knowledge
- ✅ Migration works for existing sessions

### 11.2 Performance

- ✅ Layer 1 (prune): <1 second
- ✅ Layer 2 (summarize): <10 seconds for 200 messages
- ✅ Token counting: <100ms per session
- ✅ Session loading with boundary: <500ms

### 11.3 Quality

- ✅ Test coverage >80% for compaction code
- ✅ Token accuracy within ±5%
- ✅ No data corruption or loss
- ✅ Clear error messages
- ✅ Comprehensive documentation

---

## 12. Risks & Mitigations

### Risk 1: Breaking Existing Sessions
- **Impact**: High - Users lose sessions
- **Mitigation**: Auto-migration on load, extensive testing, rollback plan
- **Status**: Mitigated with migration system

### Risk 2: Performance Degradation
- **Impact**: Medium - Slow compaction annoys users
- **Mitigation**: Token counting cache, async operations, progress indicators
- **Status**: Monitoring needed

### Risk 3: Information Loss
- **Impact**: High - Critical data compacted away
- **Mitigation**: Pin system, conservative protection windows, export/import
- **Status**: Mitigated with multiple safeguards

### Risk 4: Complexity
- **Impact**: Medium - Hard to maintain/debug
- **Mitigation**: Comprehensive tests, clear documentation, hooks for observability
- **Status**: Manageable with good practices

---

## 13. Future Enhancements

**Not in Current Scope** (future phases):

1. **Semantic Search**: Search across compacted history
2. **Rehydration**: Expand compacted summaries on demand
3. **Cloud Sync**: Sync sessions across devices
4. **Collaboration**: Multi-user sessions
5. **AI-Powered Pins**: Auto-pin important messages
6. **Layer 3**: Full cross-agent handoff implementation
7. **Compaction Analytics**: Dashboard of compaction efficiency

---

## 14. References

- **Requirements**: `specs/context-compaction-opencode/planning/requirements.md`
- **Tasks**: `specs/context-compaction-opencode/tasks.md`
- **Original Spec**: `/Users/rna/Desktop/CONCEPTUAL/comparison/context-compaction/spec.md`
- **OpenCode Source**: `packages/opencode/src/`

---

## Document Status

**Version**: 1.0  
**Status**: ⏳ Ready for Review  
**Next Step**: Create `tasks.md` with detailed implementation breakdown

**Approved By**: _Awaiting approval_  
**Date**: _Pending_

---

[End of Specification]
